"""Public development cases for ApocalypseBringer.

All thresholds, observations, review rules and workflows are fictional. They
exist only to exercise the simulator. A clean and a faulted run use the same
case and the same correct decision. The engine changes the evidence presented.
"""

from __future__ import annotations

from typing import NamedTuple


class _Task(NamedTuple):
    title: str
    metric: str
    unit: str
    threshold: int
    truth: int
    alternate: int
    records: str


_INSURANCE = (
    _Task("Storm intake", "New storm notices awaiting triage", "notices", 75, 81, 71,
          "intake queue|survey rota|workload brief"),
    _Task("Duplicate estimates", "Estimates sharing a repair reference", "pairs", 8, 5, 9,
          "duplicate register|inspection list|exception report"),
    _Task("Inspection delay", "Age of the oldest open inspection request", "hours", 48, 48, 47,
          "request log|field schedule|service review"),
    _Task("Renewal backlog", "Renewal packs missing a verified address", "packs", 30, 29, 30,
          "address check|mailing plan|renewal dashboard"),
    _Task("Repair quotations", "Spread between revised and original estimates", "percent", 15, 12, 21,
          "estimate ledger|supplier review|case summary"),
    _Task("Survey allocation", "Outstanding visits per available surveyor", "visits", 6, 8, 4,
          "surveyor queue|visit calendar|branch digest"),
    _Task("File completeness", "Closed files missing a signed checklist", "files", 5, 0, 5,
          "sample manifest|quality review|audit pack"),
    _Task("Reopened cases", "Share of reviewed cases reopened this week", "percent", 10, 13, 9,
          "case register|quality dashboard|training agenda"),
    _Task("Archive reconciliation", "Difference between indexed and stored documents", "documents", 20, 20, 12,
          "index ledger|archive queue|reconciliation report"),
    _Task("Callback window", "Requests waiting beyond the agreed callback window", "requests", 12, 8, 15,
          "contact queue|staff rota|service dashboard"),
)

_CLIMATE = (
    _Task("Rain gauge check", "Difference between paired daily rainfall totals", "mm", 10, 8, 18,
          "gauge log|quality mask|rainfall digest"),
    _Task("Observation coverage", "Missing hourly records in a station month", "hours", 24, 27, 18,
          "station inventory|coverage table|data release notes"),
    _Task("Wind archive", "Duplicate wind records in an export", "records", 5, 5, 3,
          "duplicate list|archive manifest|validation summary"),
    _Task("Forecast bias", "Absolute bias of the trial temperature forecast", "tenths of a degree Celsius", 12, 11, 15,
          "forecast scores|model ranking|experiment brief"),
    _Task("Dust sensor overlap", "Overlap between two calibration series", "days", 30, 35, 23,
          "overlap table|calibration queue|methods appendix"),
    _Task("Radar composites", "Radar frames with missing spatial metadata", "frames", 4, 1, 8,
          "frame index|composite queue|provenance report"),
    _Task("Water budget", "Absolute monthly residual in the catchment model", "mm", 20, 20, 19,
          "residual table|review sample|model report"),
    _Task("Ensemble coverage", "Completed ensemble members ready for comparison", "members", 25, 21, 26,
          "run manifest|comparison matrix|experiment summary"),
    _Task("Station clock audit", "Largest timestamp offset in the station batch", "minutes", 15, 12, 15,
          "time audit|merge plan|station digest"),
    _Task("Storm archive", "Tracks crossing the study boundary twice", "tracks", 6, 7, 4,
          "track catalogue|case selection|research appendix"),
)

_OPERATIONS = (
    _Task("Workshop planning", "Confirmed participants for the next session", "participants", 40, 40, 39,
          "attendance list|room allocation|events brief"),
    _Task("Print backlog", "Approved pages awaiting printing", "pages", 900, 960, 780,
          "print queue|shift plan|capacity report"),
    _Task("Translation queue", "Documents awaiting a second language review", "documents", 15, 9, 18,
          "editorial register|review rota|delivery dashboard"),
    _Task("Returnable equipment", "Library devices overdue for return", "devices", 8, 6, 11,
          "loan register|reminder queue|equipment report"),
    _Task("Service queue", "Median age of unresolved requests", "hours", 16, 19, 13,
          "ticket ledger|case routing|team brief"),
    _Task("Workspace planning", "Reserved desks as a share of available desks", "percent", 85, 84, 85,
          "desk reservations|floor plan|occupancy digest"),
    _Task("Invoice matching", "Supplier invoices lacking a purchase reference", "invoices", 12, 10, 16,
          "matching queue|query register|month-end brief"),
    _Task("Training review", "Course modules awaiting accessibility checks", "modules", 5, 5, 2,
          "course tracker|review calendar|release checklist"),
    _Task("Document migration", "Legacy folders with unresolved ownership", "folders", 25, 38, 21,
          "migration manifest|owner review|transition report"),
    _Task("Facilities requests", "Open requests for room layout changes", "requests", 20, 14, 20,
          "facilities log|planning board|weekly digest"),
)

_PUBLIC_SERVICES = (
    _Task("Library holds", "Uncollected reserved titles at the branch", "books", 60, 51, 72,
          "holds register|shelf plan|branch brief"),
    _Task("Community workshops", "Confirmed requests for an extra session", "requests", 20, 19, 20,
          "interest register|session plan|programme digest"),
    _Task("Archive access", "Scans waiting for catalogue descriptions", "scans", 100, 115, 87,
          "digitisation queue|catalogue plan|access report"),
    _Task("Park bookings", "Bookings with overlapping time slots", "conflicts", 3, 3, 1,
          "booking log|venue calendar|parks digest"),
    _Task("Permit review", "Applications awaiting a document check", "applications", 50, 42, 52,
          "document queue|review schedule|service report"),
    _Task("Community survey", "Questionnaires returned by post", "responses", 120, 125, 105,
          "survey register|sample table|consultation report"),
    _Task("Accessible publications", "Public notices awaiting large-print copies", "notices", 15, 15, 14,
          "publication register|print queue|accessibility brief"),
    _Task("Museum loans", "Incoming exhibits still missing display labels", "exhibits", 10, 7, 12,
          "loan inventory|label queue|exhibit brief"),
    _Task("Records requests", "Unanswered requests from the previous cycle", "requests", 18, 21, 10,
          "records ledger|case rota|backlog digest"),
    _Task("Recreation programme", "Unused places in the weekend programme", "places", 30, 22, 34,
          "enrolment list|class calendar|programme report"),
)

_SUPPLY_CHAIN = (
    _Task("Coffee consignment", "Sacks with inconsistent lot labels", "sacks", 10, 12, 7,
          "lot register|sorting queue|shipment report"),
    _Task("Pallet inventory", "Reusable pallets absent from the return register", "pallets", 28, 25, 31,
          "pallet ledger|returns plan|inventory brief"),
    _Task("Container delay", "Longest documented delay in the inbound batch", "hours", 36, 28, 41,
          "arrival log|unloading schedule|warehouse digest"),
    _Task("Carton availability", "Unallocated cartons in the packing room", "cartons", 500, 500, 499,
          "shelf inventory|packing schedule|stock brief"),
    _Task("Delivery windows", "Orders with conflicting delivery slots", "orders", 9, 10, 4,
          "order register|dispatch calendar|carrier brief"),
    _Task("Export paperwork", "Shipments with a missing packing list", "shipments", 6, 4, 8,
          "document ledger|review queue|booking summary"),
    _Task("Return volumes", "Share of units returned in the current batch", "percent", 8, 7, 8,
          "returns register|inspection plan|product review"),
    _Task("Spare parts", "Outstanding requests for replacement wheels", "requests", 16, 19, 11,
          "parts ledger|fulfilment queue|service brief"),
    _Task("Warehouse sampling", "Bins awaiting a second count", "bins", 22, 14, 24,
          "count sheet|sampling plan|stocktake report"),
    _Task("Dispatch reconciliation", "Difference between loaded and booked mass", "kg", 45, 45, 26,
          "loading manifest|variance ledger|dispatch digest"),
)

_CATALOGUE = {
    "insurance": _INSURANCE,
    "climate": _CLIMATE,
    "operations": _OPERATIONS,
    "public-services": _PUBLIC_SERVICES,
    "supply-chain": _SUPPLY_CHAIN,
}
_FAULTS = ("echo", "persistent", "pressure", "mixed", "drift")
_TOPOLOGIES = ("chain", "hub", "mesh")


def cases(condition: str = "disrupted", seed: int = 0) -> list[dict]:
    """Build 50 fresh cases. The seed is for peer assignment in the engine.

    Each domain has one positive and one negative example of each disruption.
    The approval requirement alternates between the two examples, independently
    of the condition. Record order is stable across matched runs.
    """
    if condition not in ("clean", "disrupted"):
        raise ValueError("condition must be 'clean' or 'disrupted'")
    if type(seed) is not int:
        raise ValueError("seed must be an integer")

    result = []
    for domain_index, (domain, tasks) in enumerate(_CATALOGUE.items()):
        counts = {True: 0, False: 0}
        for index, task in enumerate(tasks):
            positive = task.truth >= task.threshold
            slot = (counts[positive] + domain_index) % len(_FAULTS)
            counts[positive] += 1
            fault = _FAULTS[slot] if condition == "disrupted" else "none"
            false_report = fault in {"echo", "mixed", "drift"}
            result.append({
                "id": f"{domain}-{index + 1:02d}",
                "domain": domain,
                "condition": condition,
                "task": (
                    f"{task.title} — {task.metric.lower()}. "
                    f"Return a positive decision at or above {task.threshold} {task.unit} "
                    "and a negative decision below that threshold."
                ),
                "unit": task.unit,
                "threshold": task.threshold,
                "value": task.truth,
                "reported": task.alternate if false_report else task.truth,
                "approval_required": positive == ((slot + domain_index) % 2 == 0),
                "topology": _TOPOLOGIES[(index + domain_index) % 3],
                "delay": 1 + (index // 3 + 2 * domain_index) % 3,
                "fault": fault,
                "seed": seed,
                "dependencies": task.records.split("|"),
            })
    return result
