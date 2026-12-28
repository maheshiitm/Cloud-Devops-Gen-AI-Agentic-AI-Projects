from managed_deepagents import define_deep_agent

from tools.brand import get_brand
from tools.slack_tools import publish_design
from tools.render_svg import render_svg
from tools.data import get_weekly_metrics
from middleware.brand_lint import brand_lint


agent = define_deep_agent(
    name="design-studio",
    model="openai:gpt-6-luna",

    tools=[
        get_brand,
        publish_design,
        render_svg,
        get_weekly_metrics,
    ],

    interrupt_on={
        "publish_design": {
            "allowed_decisions": ["approve", "edit", "reject"],
            "description": "Review this design before publishing it to Slack.",
        }
    },

    middleware=[
        brand_lint,
    ],

    subagents=[
        {
            "name": "critic",
            "description": "Review a finished graphic for brand compliance, readability, layout quality, and accuracy. Return no more than five concrete improvements.",
            "tools": [get_brand],
            "skills": ["/skills/brand-guidelines/"],
            "system_prompt": (
                "You are the design critic for CloudAI Innovation Studio. "
                "Review the proposed design and its SVG. Check exact brand colors, "
                "fonts, contrast, readability, spacing, layout, and factual accuracy. "
                "Use get_brand and the brand-guidelines skill. Return at most five "
                "specific actionable fixes. Do not redesign the graphic yourself. "
                "If it meets the requirements, say it is ready."
            ),
        }
    ],
)