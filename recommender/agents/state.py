from typing import Annotated, Any, TypedDict

from typing_extensions import NotRequired


def _take_latest(_: Any, right: Any) -> Any:
    return right


def _merge_domain_results(
    left: dict[str, list[dict[str, Any]]],
    right: dict[str, list[dict[str, Any]]],
) -> dict[str, list[dict[str, Any]]]:
    merged = dict(left or {})
    merged.update(right or {})
    return merged


class GraphState(TypedDict):
    user_id: Annotated[str, _take_latest]
    session_id: Annotated[str, _take_latest]
    user_message: Annotated[str, _take_latest]
    intent: Annotated[dict, _take_latest]
    user_profile_summary: Annotated[str, _take_latest]
    domain_results: Annotated[dict[str, list[dict[str, Any]]], _merge_domain_results]
    final_recommendations: Annotated[list[dict], _take_latest]
    error: Annotated[str | None, _take_latest]
    set_narrative: NotRequired[Annotated[str, _take_latest]]
