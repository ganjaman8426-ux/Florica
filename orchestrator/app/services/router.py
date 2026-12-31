"""Матрица маршрутизации событий."""

ROUTING = {
    "ORDER_CREATED": [
        {"target_agent": "procurement_agent", "command": "CHECK_STOCK_AND_PRICE"},
        {"target_agent": "logistics_geo_agent", "command": "GEOCODE_AND_ZONE"},
    ],
    "SUPPLY_RECEIVED": [
        {"target_agent": "qa_agent", "command": "SUPPLY_INBOUND"},
    ],
    "STOCK_CONFIRMED": [
        {"target_agent": "logistics_geo_agent", "command": "GEO_MATCH_CONTRACTORS"},
    ],
    "CONTRACTOR_CANDIDATES_READY": [
        {"target_agent": "florist_agent", "command": "ASSIGN_ORDER"},
    ],
    "FLORIST_REJECTED": [
        {"target_agent": "logistics_geo_agent", "command": "RE_MATCH_NEXT_CANDIDATE"},
    ],
    "FLORIST_TIMEOUT": [
        {"target_agent": "logistics_geo_agent", "command": "RE_MATCH_NEXT_CANDIDATE"},
    ],
    "PRICE_DELTA_ALERT": [
        {"target_agent": "procurement_agent", "command": "REQUEST_ALT_QUOTES"},
        {"target_agent": "human_coordinator", "command": "APPROVAL_REQUIRED"},
    ],
    "STOCK_DEFICIT": [
        {"target_agent": "procurement_agent", "command": "REQUEST_ALT_QUOTES"},
        {"target_agent": "human_coordinator", "command": "ESCALATE"},
    ],
    "QC_PHOTO_SUBMITTED": [
        {"target_agent": "ui_ux_agent", "command": "REVIEW_QC"},
    ],
    "FLORIST_PHOTO_UPLOADED": [
        {"target_agent": "qa_agent", "command": "QC_PHOTO"},
    ],
    "QC_PASSED": [
        {"target_agent": "logistics_geo_agent", "command": "DISPATCH_PICKUP"},
    ],
    "DELIVERY_COMPLETED_PHOTO": [
        {"target_agent": "qa_agent", "command": "DELIVERY_INSTALL"},
    ],
    "DELIVERED": [
        {"target_agent": "financial_agent", "command": "COMPUTE_SPLIT_AND_RECONCILE"},
        {"target_agent": "escrow_service", "command": "RELEASE_SPLIT"},
    ],
    "CLAIM_OPENED": [
        {"target_agent": "qa_agent", "command": "CLAIM_REVIEW"},
    ],
    "CONTENT_APPROVED": [
        {"target_agent": "pr_smm_agent", "command": "GENERATE_VIDEO_BRIEF"},
        {"target_agent": "ui_ux_agent", "command": "DESIGN_THUMBNAIL_AND_OVERLAYS"},
    ],
    "ANTI_BYPASS_ALERT": [
        {"target_agent": "human_coordinator", "command": "BLOCK_AND_NOTIFY"},
    ],
}

NEXT_STATE = {
    "ORDER_CREATED": "STOCK_CHECK",
    "STOCK_CONFIRMED": "MATCHING",
    "CONTRACTOR_CANDIDATES_READY": "ASSIGNING",
    "FLORIST_REJECTED": "MATCHING",
    "FLORIST_TIMEOUT": "MATCHING",
    "QC_PHOTO_SUBMITTED": "QC_REVIEW",
    "QC_PASSED": "READY_FOR_PICKUP",
    "DELIVERED": "SETTLED",
    "CONTENT_APPROVED": "CONTENT_PRODUCTION",
    "ANTI_BYPASS_ALERT": "BLOCKED",
}

IMMEDIATE_ESCALATION = {"ANTI_BYPASS_ALERT", "STOCK_DEFICIT", "PRICE_DELTA_ALERT"}


def route(event_type: str) -> list[dict]:
    return ROUTING.get(event_type, [])
