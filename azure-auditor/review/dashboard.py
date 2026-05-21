"""Rich console dashboard for audit runs."""

from __future__ import annotations

from eval.thresholds import EvalThresholds
from models.contracts import ReviewItem, RunDashboard
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def print_run_dashboard(dashboard: RunDashboard) -> None:
    status = "DELIVERED" if dashboard.delivered else "FLAGGED"
    flag = " [red]FLAGGED[/red]" if dashboard.flagged_for_review else ""
    console.print(
        Panel(
            f"[bold]Run[/bold]: {dashboard.run_id}\n"
            f"[bold]Tenant[/bold]: {dashboard.tenant_id}\n"
            f"[bold]Score[/bold]: {dashboard.overall_score:.2f} — {status}{flag}\n"
            f"[bold]Findings[/bold]: {dashboard.total_findings} "
            f"({dashboard.critical_findings} critical)",
            title="Azure Auditor — Tier 1 Operational",
            border_style="cyan",
        )
    )

    table = Table(title="Pillar Results")
    table.add_column("Pillar")
    table.add_column("Status")
    table.add_column("Score")
    table.add_column("Retries")
    table.add_column("Tools")
    table.add_column("Tokens")
    for meta in dashboard.pillar_metadata:
        table.add_row(
            meta.pillar.value,
            meta.status.value,
            f"{meta.final_score:.2f}",
            str(meta.retries_triggered),
            str(meta.tools_called_count),
            str(meta.tokens_used),
        )
    console.print(table)

    console.print(
        f"[bold]Synthesis[/bold]: score={dashboard.synthesis_score:.2f} "
        f"retried={dashboard.synthesis_retried}"
    )
    if dashboard.flag_reasons:
        console.print("[yellow]Flag reasons:[/yellow]")
        for reason in dashboard.flag_reasons:
            console.print(f"  • {reason}")

    pending = [i for i in dashboard.human_review_items if i.status == "pending"]
    console.print(f"[bold]Review queue[/bold]: {len(pending)} pending item(s)")


def print_review_item(item: ReviewItem) -> None:
    console.print(
        Panel(
            f"[bold]Tier {item.tier}[/bold] | {item.layer}\n"
            f"[bold]Reason[/bold]: {item.reason}\n"
            f"[dim]{item.data}[/dim]",
            title=f"Review Item {item.item_id[:8]}",
            border_style="yellow" if item.tier == 2 else "green",
        )
    )


def print_delivery_status(
    run_id: str,
    final_score: float,
    delivered: bool,
    thresholds: EvalThresholds,
) -> None:
    style = "green" if delivered else "red"
    console.print(
        Panel(
            f"Run {run_id}\n"
            f"Final score: {final_score:.2f} "
            f"(threshold: {thresholds.min_overall_score_to_deliver})\n"
            f"Delivery: {'APPROVED' if delivered else 'BLOCKED — resolve Tier 2 items'}",
            title="Tier 3 Delivery Status",
            border_style=style,
        )
    )
