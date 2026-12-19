"""Light chart styling, matched to the map palette."""
PALETTE = ["#1B4A7A", "#2F9468", "#E0932E", "#D04F4F", "#8F73B0", "#1C93A8", "#3A7CC0", "#8E6473"]
NEUTRAL_SEQ = PALETTE
BAR = "#1B4A7A"


def style(fig, *, legend: bool = False):
    fig.update_layout(
        template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font=dict(family="Public Sans, Arial, sans-serif", color="#273444", size=13),
        showlegend=legend, margin=dict(l=12, r=12, t=40, b=12),
        hoverlabel=dict(bgcolor="#ffffff", font_size=13, bordercolor="#DCE2E8"),
    )
    fig.update_xaxes(gridcolor="#EDF1F5", zerolinecolor="#D9E0E7", linecolor="#D9E0E7")
    fig.update_yaxes(gridcolor="#EDF1F5", zerolinecolor="#D9E0E7", linecolor="#D9E0E7")
    return fig
