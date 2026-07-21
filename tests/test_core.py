from voice_latency_lab.core import ROUTES, measure_route, next_state, run_matrix


def test_state_machine_rejects_invalid_transitions():
    try:
        next_state("introduce", "done")
    except ValueError as error:
        assert "invalid transition" in str(error)
    else:
        raise AssertionError("expected invalid transition")


def test_matrix_captures_all_routes_and_stage_budgets():
    records, summary = run_matrix()
    assert len(records) == len(ROUTES) * 10
    assert {row["controller_mode"] for row in summary} == {"direct_llm", "state_machine"}
    assert all(record.total_turn_ms > record.stt_final_ms for record in records)


def test_state_machine_validity_is_higher_than_direct_route():
    direct = measure_route(ROUTES[0])
    controlled = measure_route(ROUTES[2])
    assert sum(row.valid_transition for row in controlled) > sum(row.valid_transition for row in direct)
