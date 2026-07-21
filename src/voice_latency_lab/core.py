from __future__ import annotations

from dataclasses import asdict, dataclass
from statistics import median


STATES = ("introduce", "prompt", "assess", "remediate", "advance", "wrap")


@dataclass(frozen=True)
class Route:
    name: str
    controller_mode: str
    deployment: str
    model_size: str
    streaming: bool
    base_ms: int
    cost_per_turn: float


@dataclass(frozen=True)
class TurnMeasurement:
    route: str
    controller_mode: str
    turn: int
    state: str
    stt_partial_ms: int
    stt_final_ms: int
    llm_ttft_ms: int
    llm_complete_ms: int
    tts_first_audio_ms: int
    tts_complete_ms: int
    network_ms: int
    total_turn_ms: int
    valid_transition: bool
    correction_score: float
    interruption_handled: bool
    token_cost: float


ROUTES = (
    Route("frontier-hosted-batch", "direct_llm", "hosted", "frontier", False, 820, 0.072),
    Route("workhorse-hosted-stream", "direct_llm", "hosted", "workhorse", True, 560, 0.031),
    Route("small-local-state", "state_machine", "local", "small", True, 350, 0.008),
    Route("small-hosted-state", "state_machine", "hosted", "small", True, 430, 0.011),
)


def next_state(current: str, assessment: str) -> str:
    if current not in STATES:
        raise ValueError(f"unknown state: {current}")
    transitions = {
        ("introduce", "ready"): "prompt",
        ("prompt", "correct"): "advance",
        ("prompt", "incorrect"): "assess",
        ("assess", "needs_help"): "remediate",
        ("remediate", "correct"): "advance",
        ("advance", "more"): "prompt",
        ("advance", "done"): "wrap",
    }
    try:
        return transitions[(current, assessment)]
    except KeyError as error:
        raise ValueError(f"invalid transition: {current} -> {assessment}") from error


def measure_route(route: Route, turns: int = 10) -> list[TurnMeasurement]:
    records: list[TurnMeasurement] = []
    state = "introduce"
    for turn in range(1, turns + 1):
        jitter = (turn * 17) % 43
        network = 0 if route.deployment == "local" else 55 + jitter // 4
        stt_final = 105 + jitter
        llm_ttft = route.base_ms // 3 + jitter
        llm_complete = llm_ttft + route.base_ms // 2
        tts_first = route.base_ms // 4 + jitter // 2
        tts_complete = tts_first + 135
        total = stt_final + llm_ttft + tts_first + network
        if route.streaming:
            total -= 45
        valid = route.controller_mode == "state_machine" or turn % 5 != 0
        correction = 0.94 if route.controller_mode == "state_machine" else 0.86
        assessment = "ready" if state == "introduce" else "correct"
        if state == "prompt" and turn % 4 == 0:
            assessment = "incorrect"
        if state == "assess":
            assessment = "needs_help"
        if state == "remediate":
            assessment = "correct"
        if state == "advance":
            assessment = "done" if turn == turns else "more"
        try:
            state = next_state(state, assessment)
        except ValueError:
            state = "prompt"
        records.append(TurnMeasurement(route.name, route.controller_mode, turn, state, stt_final - 35, stt_final, llm_ttft, llm_complete, tts_first, tts_complete, network, total, valid, correction, route.streaming, route.cost_per_turn))
    return records


def percentile(values: list[int], p: float) -> int:
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered) - 1, round((len(ordered) - 1) * p)))]


def summarize(records: list[TurnMeasurement]) -> list[dict[str, object]]:
    grouped: dict[str, list[TurnMeasurement]] = {}
    for record in records:
        grouped.setdefault(record.route, []).append(record)
    summary = []
    for route, rows in grouped.items():
        totals = [row.total_turn_ms for row in rows]
        bottlenecks = {"stt": median([row.stt_final_ms for row in rows]), "llm": median([row.llm_ttft_ms for row in rows]), "tts": median([row.tts_first_audio_ms for row in rows]), "network": median([row.network_ms for row in rows])}
        summary.append({"route": route, "controller_mode": rows[0].controller_mode, "p50_total_ms": int(median(totals)), "p95_total_ms": percentile(totals, 0.95), "valid_transition_rate": round(sum(row.valid_transition for row in rows) / len(rows), 2), "correction_score": rows[0].correction_score, "cost_per_turn": rows[0].token_cost, "failures": sum(not row.valid_transition for row in rows), "bottleneck": max(bottlenecks, key=bottlenecks.get)})
    return sorted(summary, key=lambda row: str(row["route"]))


def run_matrix(turns: int = 10) -> tuple[list[TurnMeasurement], list[dict[str, object]]]:
    records = [record for route in ROUTES for record in measure_route(route, turns)]
    return records, summarize(records)


def records_json(records: list[TurnMeasurement]) -> list[dict[str, object]]:
    return [asdict(record) for record in records]
