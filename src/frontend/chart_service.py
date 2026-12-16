import json
from collections import defaultdict

import plotly.express as px
import plotly.io as pio


COLORS = ["#6366f1", "#14b8a6", "#f59e0b", "#ef4444"]


def format_chart(fig):
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Arial", size=12),
        margin=dict(l=45, r=25, t=50, b=45),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        autosize=True,
        height=340,
    )

    return json.loads(pio.to_json(fig))


def build_dashboard_charts(data):
    charts = {}

    # 1. Orders by city
    fig = px.bar(
        data["city_performance"],
        x="city",
        y=["completed_orders", "cancelled_orders"],
        title="Order Performance by City",
        barmode="group",
        color_discrete_sequence=["#14b8a6", "#ef4444"],
        labels={
            "city": "City",
            "value": "Orders",
            "variable": "Order status"
        },
    )
    charts["city_performance"] = format_chart(fig)

    # 2. Cancellation rates
    fig = px.bar(
        data["cancellation_rates"],
        x="city",
        y="cancellation_rate_pct",
        title="Cancellation Rate by City",
        color="city",
        color_discrete_sequence=COLORS,
        labels={
            "city": "City",
            "cancellation_rate_pct": "Cancellation Rate (%)"
        },
    )
    fig.update_layout(showlegend=False)
    charts["cancellation_rates"] = format_chart(fig)

    # 3. Average delivery time
    fig = px.bar(
        data["delivery_times"],
        x="city",
        y="average_delivery_minutes",
        title="Average Delivery Time",
        color="city",
        color_discrete_sequence=COLORS,
        labels={
            "city": "City",
            "average_delivery_minutes": "Minutes"
        },
    )
    fig.add_hline(
        y=data["kpis"]["sla_target_minutes"],
        line_dash="dash",
        line_color="#ef4444",
        annotation_text="SLA Target"
    )
    fig.update_layout(showlegend=False)
    charts["delivery_times"] = format_chart(fig)

    # 4. Cancellation reasons
    reasons = defaultdict(int)

    for row in data["cancellation_reasons"]:
        reasons[row["cancellation_reason"]] += int(
            row["cancellation_count"]
        )

    reason_data = [
        {"reason": reason, "count": count}
        for reason, count in reasons.items()
    ]

    fig = px.pie(
        reason_data,
        names="reason",
        values="count",
        title="Cancellation Reasons",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    charts["cancellation_reasons"] = format_chart(fig)

    # 5. Courier availability
    fig = px.bar(
        data["courier_availability"],
        x="city",
        y="availability_rate_pct",
        title="Courier Availability by City",
        color="city",
        color_discrete_sequence=COLORS,
        labels={
            "city": "City",
            "availability_rate_pct": "Availability (%)"
        },
    )
    fig.update_layout(showlegend=False)
    charts["courier_availability"] = format_chart(fig)

    # 6. SLA breach rates
    fig = px.bar(
        data["sla_breach_rates"],
        x="city",
        y="sla_breach_rate_pct",
        title="SLA Breach Rate by City",
        color="city",
        color_discrete_sequence=COLORS,
        labels={
            "city": "City",
            "sla_breach_rate_pct": "SLA Breach Rate (%)"
        },
    )
    fig.update_layout(showlegend=False)
    charts["sla_breach_rates"] = format_chart(fig)

    return charts


# Premium dark chart theme
def format_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        font=dict(
            family="Inter, Segoe UI, Arial",
            size=12,
            color="#94a3b8"
        ),
        title=dict(
            font=dict(
                size=17,
                color="#f1f5f9"
            ),
            x=0.03
        ),
        margin=dict(l=50, r=25, t=65, b=50),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        autosize=True,
        height=350,
        hoverlabel=dict(
            bgcolor="#1e293b",
            bordercolor="#475569",
            font_color="#f8fafc"
        ),
        legend=dict(
            font=dict(color="#cbd5e1")
        ),
        colorway=[
            "#818cf8",
            "#2dd4bf",
            "#fbbf24",
            "#fb7185",
            "#38bdf8"
        ],
        bargap=0.35
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#334155",
        tickfont=dict(color="#94a3b8"),
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="rgba(148,163,184,0.10)",
        linecolor="#334155",
        tickfont=dict(color="#94a3b8"),
        zeroline=False
    )

    fig.update_traces(
        selector=dict(type="bar"),
        marker_line_width=0
    )

    return json.loads(pio.to_json(fig))
