"""Construct actual Pydantic AI agents from explicit tools and model selection."""

from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.models import Model
from pydantic_ai.usage import UsageLimits

from app.contracts.runtime import AgentSpec, ExecutionLimits
from app.runtime.registry import ToolRegistry


def create_agent[DepsT, OutputT](
    spec: AgentSpec,
    *,
    model: Model,
    output_type: type[OutputT],
    deps_type: type[DepsT],
    registry: ToolRegistry[DepsT],
) -> Agent[DepsT, OutputT]:
    """Build an SDK agent; only selected tools can execute and no request is sent."""
    tools = registry.select(
        spec.tool_ids,
        granted_permissions=set(spec.permissions),
        versions=spec.tool_versions,
    )
    return Agent(
        model=model,
        output_type=output_type,
        deps_type=deps_type,
        instructions=spec.instructions,
        name=spec.id,
        tools=tools,
        max_concurrency=spec.limits.max_concurrency,
        tool_timeout=spec.limits.timeout_seconds,
        retries=0,
    )


async def run_agent[DepsT, OutputT](
    agent: Agent[DepsT, OutputT], prompt: str, *, deps: DepsT, limits: ExecutionLimits
) -> AgentRunResult[OutputT]:
    """Apply upstream model/tool call budgets and a deadline to one SDK run."""
    import asyncio

    async with asyncio.timeout(limits.timeout_seconds):
        return await agent.run(
            prompt,
            deps=deps,
            usage_limits=UsageLimits(
                request_limit=limits.max_model_requests,
                tool_calls_limit=limits.max_tool_calls,
                total_tokens_limit=limits.max_tokens,
            ),
        )
