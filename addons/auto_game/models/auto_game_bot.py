import random

from odoo import api, fields, models


class AutoGameBot(models.Model):
    _name = "auto.game.bot"
    _description = "Autonomous Arena Bot"

    name = fields.Char(required=True)
    power = fields.Integer(default=lambda self: random.randint(8, 16))
    defense = fields.Integer(default=lambda self: random.randint(6, 14))
    agility = fields.Integer(default=lambda self: random.randint(6, 14))
    spirit = fields.Integer(default=lambda self: random.randint(6, 14))
    strategy = fields.Selection(
        [
            ("balanced", "Balanced"),
            ("aggressive", "Aggressive"),
            ("defensive", "Defensive"),
            ("trickster", "Trickster"),
        ],
        default="balanced",
        required=True,
    )
    rating = fields.Integer(compute="_compute_rating", store=True)

    @api.depends("power", "defense", "agility", "spirit")
    def _compute_rating(self):
        for bot in self:
            bot.rating = int((bot.power * 1.2) + (bot.defense * 1.1) + bot.agility + (bot.spirit * 0.9))
