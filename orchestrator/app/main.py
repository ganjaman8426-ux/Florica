"""FastAPI-приложение центрального оркестратора."""
from fastapi import FastAPI

from app import schemas
from app import coordinators
from app.services import orchestrator, split

app = FastAPI(title="Core Orchestrator", version="0.1.0")


@app.post("/decide", response_model=schemas.OrchestratorDecision)
async def decide(req: schemas.DecideRequest):
    r = orchestrator.decide(req.model_dump())
    return schemas.OrchestratorDecision(
        correlation_id=r["correlation_id"],
        order_id=r["order_id"],
        next_state=r["next_state"],
        commands=[schemas.AgentCommand(**c) for c in r["commands"]],
        escrow_gate_passed=r["escrow_gate_passed"],
        escalation_required=r["escalation_required"],
        escalation_reason=r["escalation_reason"],
        coordinator=r["coordinator"],
        warnings=r["warnings"],
    )


@app.get("/coordinators")
async def list_coordinators():
    return coordinators.COORDINATORS


@app.post("/split/calculate")
async def calculate(order_total_mdl: float):
    return split.calculate_split(order_total_mdl)


@app.post("/split/validate")
async def validate(data: schemas.EscrowSplit):
    return {"valid": True, "escrow_status": data.escrow_status}
