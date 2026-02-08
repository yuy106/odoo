{
    "name": "Auto Game Arena",
    "version": "1.0",
    "category": "Tools",
    "summary": "Autonomous arena matches with zero human interference.",
    "description": """
Create and run fully automated arena matches between bots.
Matches run on a schedule and record battle logs without manual input.
""",
    "depends": ["base"],
    "data": [
        "security/ir.model.access.csv",
        "data/auto_game_data.xml",
        "data/auto_game_cron.xml",
        "views/auto_game_views.xml",
    ],
    "license": "LGPL-3",
    "application": True,
}
