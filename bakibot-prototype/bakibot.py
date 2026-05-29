"""
BakiBot — minimal working prototype.

Demonstrates the full architecture from Ch 22 Milestone 1 in ~500 lines:
- Invoice ingestion (mock OCR with structured output)
- SQLite storage with tenant scoping
- Vector RAG (real cosine similarity, deterministic pseudo-embeddings)
- Agent loop (deterministic mock LLM that picks tool calls based on intent)
- Tool registry with NDPR schemas
- Chase state machine with idempotency
- HITL approval flow
- Audit log

Run:
    python3 bakibot.py demo

No external dependencies. Standard library only.
"""
from __future__ import annotations

import sqlite3
import json
import hashlib
import re
import sys
from dataclasses import dataclass, asdict, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Optional

DB_PATH = Path(__file__).parent / "bakibot.db"


# ===========================================================================
# DB layer (Q12 — tenant scoping enforced server-side)
# ===========================================================================

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        phone TEXT NOT NULL,
        business_name TEXT,
        default_language TEXT DEFAULT 'hi-en',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS invoices (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id),
        invoice_number TEXT,
        client_name TEXT NOT NULL,
        client_phone TEXT,
        amount REAL NOT NULL,
        issue_date TEXT NOT NULL,
        due_date TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        paid_amount REAL DEFAULT 0,
        raw_text TEXT,
        embedding TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_invoices_user ON invoices(user_id);

    CREATE TABLE IF NOT EXISTS chases (
        id TEXT PRIMARY KEY,
        invoice_id TEXT NOT NULL REFERENCES invoices(id),
        user_id TEXT NOT NULL,
        state TEXT DEFAULT 'pending',
        chase_count INTEGER DEFAULT 0,
        last_message TEXT,
        last_message_at TEXT,
        awaiting_hitl INTEGER DEFAULT 0,
        idempotency_key TEXT UNIQUE,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        actor TEXT NOT NULL,
        event_type TEXT NOT NULL,
        payload TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()
    conn.close()


def audit(user_id: str | None, actor: str, event_type: str, payload: dict) -> None:
    conn = get_db()
    conn.execute(
        "INSERT INTO audit_log(user_id, actor, event_type, payload) VALUES (?, ?, ?, ?)",
        (user_id, actor, event_type, json.dumps(payload, default=str)),
    )
    conn.commit()
    conn.close()


# ===========================================================================
# Embeddings + RAG (Ch 14 — vanilla RAG for personal data)
# Uses deterministic pseudo-embeddings: reproducible without external models.
# Real production: AI4Bharat IndicSBERT (Ch 17 Q2 decision).
# ===========================================================================

def embed(text: str, dim: int = 64) -> list[float]:
    """Deterministic pseudo-embedding — token-shingle hashing.
    Real: SentenceTransformer. This: enough to demonstrate cosine ranking.
    """
    text = text.lower()
    tokens = re.findall(r"\w+", text)
    vec = [0.0] * dim
    for token in tokens:
        h = int(hashlib.md5(token.encode()).hexdigest(), 16)
        for i in range(dim):
            sign = 1 if (h >> i) & 1 else -1
            vec[i] += sign / (1 + len(token))
    # 2-grams add semantic flavor
    for a, b in zip(tokens, tokens[1:]):
        h = int(hashlib.md5(f"{a}_{b}".encode()).hexdigest(), 16)
        for i in range(dim):
            sign = 1 if (h >> i) & 1 else -1
            vec[i] += 0.5 * sign / (2 + len(a) + len(b))
    norm = sum(x * x for x in vec) ** 0.5 or 1.0
    return [x / norm for x in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def search_invoices(user_id: str, query: str, limit: int = 5,
                    status: Optional[str] = None) -> list[dict]:
    """Hybrid: SQL filter (exact, fast) + vector rerank (semantic).
    Always scopes by user_id (TRACT-T defense).
    """
    qvec = embed(query)
    conn = get_db()
    sql = "SELECT * FROM invoices WHERE user_id = ?"
    args: list[Any] = [user_id]
    if status:
        sql += " AND status = ?"
        args.append(status)
    rows = conn.execute(sql, args).fetchall()
    conn.close()

    scored = []
    for row in rows:
        if not row["embedding"]:
            continue
        evec = json.loads(row["embedding"])
        scored.append((cosine(qvec, evec), dict(row)))
    scored.sort(reverse=True, key=lambda x: x[0])
    return [{"score": round(s, 3), **d} for s, d in scored[:limit]]


# ===========================================================================
# Mock vision OCR (Q1 — Gemini 2.5 Pro in real build)
# Deterministic: same input → same output. Pretends to OCR a file path.
# ===========================================================================

MOCK_INVOICES = {
    "invoice_acme_2026_03_15.pdf": {
        "invoice_number": "INV-2026-0143",
        "client_name": "ACME Industries",
        "client_phone": "+919876543210",
        "amount": 25000.0,
        "issue_date": "2026-03-15",
        "due_date": "2026-04-15",
        "raw_text": "Invoice INV-2026-0143 from FreelancerCo to ACME Industries. "
                    "Amount Rs 25,000. Issued 15-03-2026. Due 15-04-2026. "
                    "Items: web development consulting Q1 2026.",
    },
    "invoice_zentrix_2026_02_28.pdf": {
        "invoice_number": "INV-2026-0098",
        "client_name": "Zentrix Solutions",
        "client_phone": "+919823456789",
        "amount": 67500.0,
        "issue_date": "2026-02-28",
        "due_date": "2026-03-30",
        "raw_text": "Invoice INV-2026-0098 from FreelancerCo to Zentrix Solutions. "
                    "Amount Rs 67,500. Issued 28-02-2026. Due 30-03-2026. "
                    "Items: brand identity design + 3 logo variants.",
    },
    "invoice_acme_2026_04_02.pdf": {
        "invoice_number": "INV-2026-0188",
        "client_name": "ACME Industries",
        "client_phone": "+919876543210",
        "amount": 12000.0,
        "issue_date": "2026-04-02",
        "due_date": "2026-05-02",
        "raw_text": "Invoice INV-2026-0188 from FreelancerCo to ACME Industries. "
                    "Amount Rs 12,000. Issued 02-04-2026. Due 02-05-2026. "
                    "Items: maintenance retainer April 2026.",
    },
}


def parse_invoice_vision(file_path: str) -> dict:
    name = Path(file_path).name
    if name not in MOCK_INVOICES:
        raise ValueError(f"Mock vision: unknown file '{name}'. Available: {list(MOCK_INVOICES)}")
    return MOCK_INVOICES[name]


# ===========================================================================
# Tools (Q6 — NDPR-defined schemas + server-side implementations)
# ===========================================================================

TOOL_SCHEMAS = [
    {
        "name": "query_invoices",
        "description": (
            "Query the user's invoices. Use for status questions, totals, "
            "lookups by client. Always scoped to the current user."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "enum": ["pending", "paid", "overdue"]},
                "client_name": {"type": "string"},
                "semantic_query": {"type": "string"},
                "limit": {"type": "integer", "default": 5},
            },
        },
    },
    {
        "name": "send_whatsapp",
        "description": (
            "Send a WhatsApp message to a client. REQUIRES approved=True. "
            "Idempotency_key must be unique per chase+day."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "to_phone": {"type": "string"},
                "message": {"type": "string", "maxLength": 500},
                "idempotency_key": {"type": "string"},
                "approved": {"type": "boolean"},
            },
            "required": ["to_phone", "message", "idempotency_key", "approved"],
        },
    },
    {
        "name": "compose_chase_message",
        "description": (
            "Compose a chase message for an invoice based on days_overdue. "
            "Tone: polite (0-7 days), clear (8-14), firm (15-29), escalation (30+)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "invoice_id": {"type": "string"},
                "language": {"type": "string", "enum": ["en", "hi-en", "hi"]},
            },
            "required": ["invoice_id"],
        },
    },
]


def tool_query_invoices(user_id: str, status: Optional[str] = None,
                        client_name: Optional[str] = None,
                        semantic_query: Optional[str] = None,
                        limit: int = 5) -> list[dict]:
    """Real implementation. Scoped by user_id."""
    if semantic_query:
        return search_invoices(user_id, semantic_query, limit=limit, status=status)

    conn = get_db()
    sql = "SELECT id, invoice_number, client_name, amount, due_date, status FROM invoices WHERE user_id = ?"
    args: list[Any] = [user_id]
    if status:
        sql += " AND status = ?"
        args.append(status)
    if client_name:
        sql += " AND lower(client_name) LIKE ?"
        args.append(f"%{client_name.lower()}%")
    sql += " ORDER BY due_date ASC LIMIT ?"
    args.append(limit)
    rows = [dict(r) for r in conn.execute(sql, args).fetchall()]
    conn.close()
    return rows


def tool_send_whatsapp(user_id: str, to_phone: str, message: str,
                       idempotency_key: str, approved: bool) -> dict:
    if not approved:
        return {"success": False, "requires_hitl": True,
                "error": "HITL approval required for first chase / escalations"}

    # Idempotency check (Ch 10 AICL pattern Idempotent)
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM chases WHERE idempotency_key = ?",
        (idempotency_key,),
    ).fetchone()
    if existing:
        conn.close()
        return {"success": True, "deduped": True, "message_id": existing["id"]}

    # Real: call WhatsApp Business Graph API. Mock: log + return.
    msg_id = hashlib.sha1(idempotency_key.encode()).hexdigest()[:12]
    audit(user_id, "agent", "whatsapp_sent", {
        "idempotency_key": idempotency_key,
        "to": to_phone,
        "message": message,
        "message_id": msg_id,
    })
    conn.close()
    return {"success": True, "message_id": msg_id, "to": to_phone}


def tool_compose_chase(user_id: str, invoice_id: str,
                       language: str = "hi-en") -> dict:
    """Reads invoice → generates message based on days_overdue + skill tone."""
    conn = get_db()
    inv = conn.execute(
        "SELECT * FROM invoices WHERE id = ? AND user_id = ?",
        (invoice_id, user_id),
    ).fetchone()
    conn.close()
    if not inv:
        return {"error": "invoice not found or not owned by user"}

    due = datetime.strptime(inv["due_date"], "%Y-%m-%d").date()
    days_overdue = max(0, (date.today() - due).days)

    # Tone selection (Skill chase_payment, reference/tone_examples)
    tone = ("polite" if days_overdue <= 7 else
            "clear" if days_overdue <= 14 else
            "firm" if days_overdue < 30 else "escalation")

    templates_hi_en = {
        "polite": (f"Namaste {inv['client_name']}! Hope all good. Just a friendly "
                   f"reminder — invoice {inv['invoice_number']} for ₹{inv['amount']:.0f} "
                   f"was due on {inv['due_date']}. When can I expect payment?"),
        "clear": (f"Hi {inv['client_name']}, following up on invoice {inv['invoice_number']} "
                  f"(₹{inv['amount']:.0f}, due {inv['due_date']}). It's now {days_overdue} "
                  f"days overdue. Could you please confirm payment timeline?"),
        "firm": (f"Hi {inv['client_name']}, invoice {inv['invoice_number']} for "
                 f"₹{inv['amount']:.0f} is now {days_overdue} days past due. "
                 f"Please share a confirmed payment date today."),
        "escalation": (f"[REQUIRES HITL] Invoice {inv['invoice_number']} is {days_overdue} "
                       f"days overdue. Draft escalation pending user approval."),
    }
    templates_en = {
        "polite": (f"Hi {inv['client_name']}, friendly reminder — invoice "
                   f"{inv['invoice_number']} for ₹{inv['amount']:.0f} was due on "
                   f"{inv['due_date']}. Could you confirm when payment is coming?"),
        "clear": (f"Hi {inv['client_name']}, invoice {inv['invoice_number']} "
                  f"(₹{inv['amount']:.0f}) is {days_overdue} days overdue. "
                  f"Please share an expected payment date."),
        "firm": (f"Hi {inv['client_name']}, invoice {inv['invoice_number']} for "
                 f"₹{inv['amount']:.0f} is now {days_overdue} days past due. "
                 f"Please confirm payment today."),
        "escalation": (f"[REQUIRES HITL] Invoice {inv['invoice_number']} is "
                       f"{days_overdue} days overdue."),
    }
    msg = templates_en[tone] if language == "en" else templates_hi_en[tone]

    return {
        "invoice_id": invoice_id,
        "client_phone": inv["client_phone"],
        "tone": tone,
        "language": language,
        "days_overdue": days_overdue,
        "message": msg,
        "amount": inv["amount"],
        "requires_hitl": tone == "escalation" or inv["amount"] > 100000,
    }


def dispatch_tool(name: str, args: dict, user_id: str) -> Any:
    if name == "query_invoices":
        return tool_query_invoices(user_id, **args)
    if name == "send_whatsapp":
        return tool_send_whatsapp(user_id, **args)
    if name == "compose_chase_message":
        return tool_compose_chase(user_id, **args)
    return {"error": f"unknown tool {name}"}


# ===========================================================================
# Mock LLM (Ch 21 — agent loop)
# Deterministic intent parsing instead of real model. Returns tool calls
# based on input keywords. Real build: Anthropic Agent SDK.
# ===========================================================================

@dataclass
class LLMResponse:
    text: str = ""
    tool_calls: list[dict] = field(default_factory=list)
    stop_reason: str = "end_turn"


def mock_llm(messages: list[dict], user_id: str) -> LLMResponse:
    """Deterministic mock. Inspects last user/tool message; returns tool call or text."""
    last = messages[-1]
    content = last["content"] if isinstance(last["content"], str) else ""

    # If last message is tool result, model formulates final answer
    if last.get("role") == "user" and isinstance(last["content"], list):
        # Tool results came back — produce text reply
        results = [b for b in last["content"] if b.get("type") == "tool_result"]
        if results:
            data = results[-1]["content"]
            return LLMResponse(text=_summarize_tool_result(data), stop_reason="end_turn")

    text = content.lower() if isinstance(content, str) else ""

    # Intent: query pending
    if "pending" in text or "kitna" in text or "how much" in text or "owe" in text:
        return LLMResponse(tool_calls=[{
            "id": "tc_1",
            "name": "query_invoices",
            "input": {"status": "pending", "limit": 10},
        }], stop_reason="tool_use")

    # Intent: query by client
    m = re.search(r"(acme|zentrix)", text)
    if m and ("status" in text or "what" in text):
        return LLMResponse(tool_calls=[{
            "id": "tc_2",
            "name": "query_invoices",
            "input": {"client_name": m.group(1)},
        }], stop_reason="tool_use")

    # Intent: compose chase
    m = re.search(r"reminder.*?(inv-[\w-]+|[a-f0-9-]{8,})|chase.*?(inv-[\w-]+|[a-f0-9-]{8,})",
                  text, re.IGNORECASE)
    if "remind" in text or "chase" in text:
        # find invoice id mentioned (or fall back to first pending)
        invoice_match = re.search(r"(INV-[\w-]+|[a-f0-9-]{8,})", content, re.IGNORECASE)
        if invoice_match:
            inv_ref = invoice_match.group(1)
            return LLMResponse(tool_calls=[{
                "id": "tc_3",
                "name": "compose_chase_message",
                "input": {"invoice_id": inv_ref, "language": "hi-en"},
            }], stop_reason="tool_use")

    # Default: text reply
    return LLMResponse(text="I can help with: 'show pending invoices', "
                            "'status of ACME', or 'send a reminder for INV-X'.",
                       stop_reason="end_turn")


def _summarize_tool_result(data: Any) -> str:
    if isinstance(data, list):
        if not data:
            return "No matching invoices."
        if "amount" in data[0] and "client_name" in data[0]:
            total = sum(r["amount"] for r in data)
            top = "\n".join(f"  - {r['client_name']}: ₹{r['amount']:.0f} "
                            f"(due {r['due_date']}, {r['status']})"
                            for r in data[:5])
            return f"Found {len(data)} invoice(s). Total ₹{total:.0f}.\n{top}"
    if isinstance(data, dict):
        if "message" in data and "tone" in data:
            return (f"Drafted chase message ({data['tone']}, "
                    f"{data['days_overdue']} days overdue):\n\n"
                    f"  → To: {data['client_phone']}\n"
                    f"  → \"{data['message']}\"\n\n"
                    f"{'⚠ HITL approval required.' if data['requires_hitl'] else '✓ Auto-send eligible.'}")
        if "success" in data:
            return f"WhatsApp send: success={data['success']}, message_id={data.get('message_id')}"
    return json.dumps(data, default=str, indent=2)


# ===========================================================================
# Agent loop (Ch 10 + Ch 21 + Ch 22)
# ===========================================================================

MAX_ITERATIONS = 8


def run_agent(user_id: str, user_message: str) -> dict:
    print(f"\n{'─' * 72}")
    print(f"[USER] {user_message}")
    print(f"{'─' * 72}")

    messages: list[dict] = [{"role": "user", "content": user_message}]

    for iteration in range(MAX_ITERATIONS):
        response = mock_llm(messages, user_id)

        if response.stop_reason == "end_turn":
            print(f"[AGENT] {response.text}")
            audit(user_id, "agent", "agent_reply", {
                "user_message": user_message, "reply": response.text,
                "iterations": iteration + 1,
            })
            return {"reply": response.text, "iterations": iteration + 1}

        # Tool use
        messages.append({
            "role": "assistant",
            "content": [{"type": "tool_use", **tc} for tc in response.tool_calls],
        })

        tool_results = []
        for tc in response.tool_calls:
            print(f"[TOOL CALL] {tc['name']}({json.dumps(tc['input'])})")
            result = dispatch_tool(tc["name"], tc["input"], user_id)
            print(f"[TOOL RESULT] {json.dumps(result, default=str)[:200]}")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tc["id"],
                "content": result,
            })

        messages.append({"role": "user", "content": tool_results})

    print("[AGENT] Hit iteration cap.")
    return {"reply": "Hit iteration cap.", "iterations": MAX_ITERATIONS}


# ===========================================================================
# State machine for chase lifecycle (Ch 29 — persistent)
# ===========================================================================

def run_chase_for_invoice(user_id: str, invoice_id: str) -> dict:
    """One step of the chase state machine for a single invoice."""
    conn = get_db()
    inv = conn.execute(
        "SELECT * FROM invoices WHERE id = ? AND user_id = ?",
        (invoice_id, user_id),
    ).fetchone()
    if not inv:
        conn.close()
        return {"error": "invoice not found"}
    if inv["status"] == "paid":
        conn.close()
        return {"state": "paid", "skipped": True}

    due = datetime.strptime(inv["due_date"], "%Y-%m-%d").date()
    days_overdue = max(0, (date.today() - due).days)

    if days_overdue == 0:
        conn.close()
        return {"state": "due_today", "action": "no_chase_yet"}

    # Idempotency key per chase+day (Ch 10 AICL Idempotent)
    idem = f"chase_{invoice_id}_day_{days_overdue}"
    existing_chase = conn.execute(
        "SELECT * FROM chases WHERE idempotency_key = ?", (idem,)
    ).fetchone()
    if existing_chase:
        conn.close()
        return {"state": "already_chased", "idempotency_key": idem}

    # Compose
    composed = tool_compose_chase(user_id, invoice_id)

    # State decision
    if composed["requires_hitl"]:
        new_state = "awaiting_hitl"
        chase_id = hashlib.sha1(idem.encode()).hexdigest()[:16]
        conn.execute("""
            INSERT INTO chases(id, invoice_id, user_id, state, last_message,
                               last_message_at, awaiting_hitl, idempotency_key)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?)
        """, (chase_id, invoice_id, user_id, new_state, composed["message"],
              datetime.utcnow().isoformat(), idem))
        conn.commit()
        conn.close()
        audit(user_id, "scheduler", "chase_hitl_enqueued", {
            "chase_id": chase_id, "invoice_id": invoice_id,
            "tone": composed["tone"], "days_overdue": days_overdue,
        })
        return {"state": new_state, "chase_id": chase_id, "draft": composed["message"]}

    # Auto-send (templated repeat)
    chase_id = hashlib.sha1(idem.encode()).hexdigest()[:16]
    send_result = tool_send_whatsapp(
        user_id=user_id,
        to_phone=composed["client_phone"],
        message=composed["message"],
        idempotency_key=idem,
        approved=True,                                  # auto-approve repeat templates
    )
    new_state = (
        "chase_1" if days_overdue <= 7 else
        "chase_2" if days_overdue <= 14 else
        "chase_3"
    )
    conn.execute("""
        INSERT INTO chases(id, invoice_id, user_id, state, last_message,
                           last_message_at, awaiting_hitl, idempotency_key,
                           chase_count)
        VALUES (?, ?, ?, ?, ?, ?, 0, ?, 1)
    """, (chase_id, invoice_id, user_id, new_state, composed["message"],
          datetime.utcnow().isoformat(), idem))
    conn.commit()
    conn.close()
    audit(user_id, "scheduler", "chase_sent", {
        "chase_id": chase_id, "invoice_id": invoice_id,
        "tone": composed["tone"], "days_overdue": days_overdue,
        "send_result": send_result,
    })
    return {"state": new_state, "chase_id": chase_id, "send_result": send_result,
            "message_sent": composed["message"]}


def approve_chase(user_id: str, chase_id: str) -> dict:
    """User approves a HITL-pending chase. Send the previously drafted message."""
    conn = get_db()
    chase = conn.execute(
        "SELECT * FROM chases WHERE id = ? AND user_id = ?", (chase_id, user_id)
    ).fetchone()
    if not chase:
        conn.close()
        return {"error": "chase not found"}
    if not chase["awaiting_hitl"]:
        conn.close()
        return {"error": "chase not awaiting approval"}

    inv = conn.execute(
        "SELECT * FROM invoices WHERE id = ?", (chase["invoice_id"],)
    ).fetchone()
    conn.close()

    result = tool_send_whatsapp(
        user_id=user_id,
        to_phone=inv["client_phone"],
        message=chase["last_message"],
        idempotency_key=chase["idempotency_key"],
        approved=True,
    )
    conn = get_db()
    conn.execute(
        "UPDATE chases SET awaiting_hitl = 0, state = ?, chase_count = chase_count + 1 WHERE id = ?",
        ("chase_1", chase_id),
    )
    conn.commit()
    conn.close()
    audit(user_id, "user", "hitl_approved", {"chase_id": chase_id, "send": result})
    return {"approved": True, "send": result}


# ===========================================================================
# Ingestion pipeline
# ===========================================================================

def ingest_invoice(user_id: str, file_path: str) -> dict:
    extracted = parse_invoice_vision(file_path)
    invoice_id = hashlib.sha1(
        f"{user_id}_{extracted['invoice_number']}".encode()
    ).hexdigest()[:16]

    emb = embed(extracted["raw_text"])

    conn = get_db()
    conn.execute("""
        INSERT OR REPLACE INTO invoices
            (id, user_id, invoice_number, client_name, client_phone, amount,
             issue_date, due_date, raw_text, embedding)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (invoice_id, user_id, extracted["invoice_number"], extracted["client_name"],
          extracted["client_phone"], extracted["amount"], extracted["issue_date"],
          extracted["due_date"], extracted["raw_text"], json.dumps(emb)))
    conn.commit()
    conn.close()

    audit(user_id, "user", "invoice_ingested", {
        "invoice_id": invoice_id, "invoice_number": extracted["invoice_number"],
        "amount": extracted["amount"],
    })
    return {"invoice_id": invoice_id, **extracted}


# ===========================================================================
# Demo runner
# ===========================================================================

def seed_user(user_id: str = "user_priya_001",
              email: str = "priya@freelance.in",
              business: str = "Priya Designs") -> str:
    conn = get_db()
    conn.execute("""
        INSERT OR REPLACE INTO users(id, email, phone, business_name, default_language)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, email, "+919999999999", business, "hi-en"))
    conn.commit()
    conn.close()
    return user_id


def reset_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_db()


def hr(title: str = "") -> None:
    print(f"\n{'═' * 72}")
    if title:
        print(f"  {title}")
        print("═" * 72)


def demo() -> None:
    reset_db()
    user_id = seed_user()

    hr("STEP 1 — INGEST 3 INVOICES (mock vision OCR + RAG embedding)")
    files = [
        "invoice_acme_2026_03_15.pdf",
        "invoice_zentrix_2026_02_28.pdf",
        "invoice_acme_2026_04_02.pdf",
    ]
    for f in files:
        result = ingest_invoice(user_id, f)
        print(f"  ✓ {result['invoice_number']} — {result['client_name']} — "
              f"₹{result['amount']:.0f} — due {result['due_date']}")

    hr("STEP 2 — AGENT QUERY: 'Kitna paisa pending hai?'")
    run_agent(user_id, "Kitna paisa pending hai is month?")

    hr("STEP 3 — AGENT QUERY: 'What's the status of ACME?'")
    run_agent(user_id, "What is the status of ACME invoices?")

    hr("STEP 4 — RAG SEMANTIC SEARCH (vector similarity over invoices)")
    results = search_invoices(user_id, "brand identity logo design", limit=3)
    for r in results:
        print(f"  score={r['score']:.3f}  {r['client_name']} — {r['invoice_number']} "
              f"— ₹{r['amount']:.0f}")

    hr("STEP 5 — STATE MACHINE: run chase for each pending invoice")
    conn = get_db()
    pending = conn.execute(
        "SELECT id, invoice_number, due_date FROM invoices WHERE user_id = ? AND status = 'pending'",
        (user_id,)
    ).fetchall()
    conn.close()
    for inv in pending:
        result = run_chase_for_invoice(user_id, inv["id"])
        print(f"  {inv['invoice_number']} (due {inv['due_date']})  →  state={result['state']}")
        if "draft" in result:
            print(f"      DRAFT (HITL pending): \"{result['draft'][:80]}...\"")
        elif "message_sent" in result:
            print(f"      AUTO-SENT: \"{result['message_sent'][:80]}...\"")

    hr("STEP 6 — IDEMPOTENCY CHECK: re-run scheduler same day, expect skips")
    for inv in pending:
        result = run_chase_for_invoice(user_id, inv["id"])
        print(f"  {inv['invoice_number']}  →  {result['state']}  (idempotency working)")

    hr("STEP 7 — HITL APPROVAL: user approves any pending HITL chase")
    conn = get_db()
    pending_hitl = conn.execute(
        "SELECT id, invoice_id FROM chases WHERE user_id = ? AND awaiting_hitl = 1",
        (user_id,)
    ).fetchall()
    conn.close()
    for chase in pending_hitl:
        result = approve_chase(user_id, chase["id"])
        print(f"  approved chase {chase['id'][:8]}... → send_success={result['send']['success']}")

    hr("STEP 8 — TENANT SCOPING TEST (defense): query as another user")
    other_user = seed_user("user_other_999", email="other@x.in", business="Other Co")
    rows = tool_query_invoices(other_user, status="pending")
    print(f"  Other user ({other_user}) sees {len(rows)} invoices.  "
          f"{'✓ TENANT ISOLATION HOLDS' if len(rows) == 0 else '✗ LEAK!'}")

    hr("STEP 9 — AUDIT LOG (last 8 events)")
    conn = get_db()
    rows = conn.execute(
        "SELECT created_at, actor, event_type, payload FROM audit_log ORDER BY id DESC LIMIT 8"
    ).fetchall()
    conn.close()
    for r in reversed(rows):
        payload = json.loads(r["payload"])
        keys = ", ".join(f"{k}={str(v)[:30]}" for k, v in list(payload.items())[:3])
        print(f"  [{r['created_at']}] {r['actor']:<10} {r['event_type']:<26} {keys}")

    hr("DONE")
    print(f"  DB path: {DB_PATH}")
    print(f"  Inspect: sqlite3 {DB_PATH} 'select * from chases;'")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
    else:
        print("Usage: python3 bakibot.py demo")
