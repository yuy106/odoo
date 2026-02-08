import random

from odoo import api, fields, models


class AutoGameMatch(models.Model):
    _name = "auto.game.match"
    _description = "Autonomous Arena Match"
    _order = "id desc"

    name = fields.Char(required=True, default="New Arena Match")
    seed = fields.Integer(default=lambda self: random.randint(1000, 9999))
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("running", "Running"),
            ("done", "Done"),
        ],
        default="draft",
        required=True,
    )
    bot_a_id = fields.Many2one("auto.game.bot", required=True)
    bot_b_id = fields.Many2one("auto.game.bot", required=True)
    winner_id = fields.Many2one("auto.game.bot", readonly=True)
    rounds = fields.Integer(readonly=True)
    log = fields.Text(readonly=True)

    def action_run_match(self):
        for match in self:
            if match.state != "draft":
                continue
            match.state = "running"
            winner, log_lines, rounds = match._simulate_match(match.bot_a_id, match.bot_b_id, match.seed)
            match.write(
                {
                    "state": "done",
                    "winner_id": winner.id if winner else False,
                    "log": "\n".join(log_lines),
                    "rounds": rounds,
                }
            )

    def _simulate_match(self, bot_a, bot_b, seed):
        rng = random.Random(seed)
        log_lines = [
            f"Seed {seed}. {bot_a.name} vs {bot_b.name} enters the arena.",
        ]
        state_a = _ArenaState.from_bot(bot_a)
        state_b = _ArenaState.from_bot(bot_b)
        rounds = 0
        while state_a.health > 0 and state_b.health > 0 and rounds < 30:
            rounds += 1
            log_lines.append(f"-- Round {rounds} --")
            order = self._turn_order(state_a, state_b, rng)
            for attacker, defender in order:
                if attacker.health <= 0 or defender.health <= 0:
                    continue
                action = self._choose_action(attacker, defender, rng)
                log_lines.extend(self._resolve_action(attacker, defender, action, rng))
            log_lines.append(
                f"Health: {bot_a.name} {state_a.health} | {bot_b.name} {state_b.health}"
            )
        winner = state_a.bot if state_a.health > state_b.health else state_b.bot
        if state_a.health == state_b.health:
            winner = state_a.bot if state_a.spirit >= state_b.spirit else state_b.bot
        log_lines.append(f"Winner: {winner.name}")
        return winner, log_lines, rounds

    def _turn_order(self, state_a, state_b, rng):
        initiative_a = state_a.agility + rng.randint(0, 6)
        initiative_b = state_b.agility + rng.randint(0, 6)
        if initiative_a >= initiative_b:
            return [(state_a, state_b), (state_b, state_a)]
        return [(state_b, state_a), (state_a, state_b)]

    def _choose_action(self, attacker, defender, rng):
        if attacker.strategy == "aggressive":
            if attacker.health < 35 and rng.random() < 0.3:
                return "heal"
            return "attack"
        if attacker.strategy == "defensive":
            if attacker.health < 50:
                return "heal"
            return "guard" if rng.random() < 0.6 else "attack"
        if attacker.strategy == "trickster":
            return rng.choice(["focus", "attack", "guard"])
        if attacker.health < 40 and rng.random() < 0.4:
            return "heal"
        return rng.choice(["attack", "guard", "focus"])

    def _resolve_action(self, attacker, defender, action, rng):
        if action == "attack":
            return self._resolve_attack(attacker, defender, rng)
        if action == "guard":
            attacker.guard += int(attacker.defense * 0.5)
            return [f"{attacker.bot.name} guards and braces for impact."]
        if action == "focus":
            attacker.focus += int(attacker.agility * 0.4) + 2
            return [f"{attacker.bot.name} focuses, charging the next strike."]
        if action == "heal":
            heal_amount = int(attacker.spirit * 1.4) + rng.randint(2, 8)
            attacker.health = min(attacker.max_health, attacker.health + heal_amount)
            return [f"{attacker.bot.name} restores {heal_amount} health."]
        return []

    def _resolve_attack(self, attacker, defender, rng):
        base = attacker.power + rng.randint(1, 8) + attacker.focus
        guard_reduction = defender.guard + int(defender.defense * 0.6)
        damage = max(1, base - guard_reduction)
        defender.health = max(0, defender.health - damage)
        attacker.focus = 0
        defender.guard = max(0, defender.guard - int(defender.defense * 0.2))
        return [
            f"{attacker.bot.name} strikes for {damage} damage.",
        ]

    @api.model
    def _cron_run_matches(self):
        matches = self.search([("state", "=", "draft")], limit=5)
        matches.action_run_match()


class _ArenaState:
    def __init__(self, bot, health, power, defense, agility, spirit, strategy):
        self.bot = bot
        self.health = health
        self.max_health = health
        self.power = power
        self.defense = defense
        self.agility = agility
        self.spirit = spirit
        self.strategy = strategy
        self.guard = 0
        self.focus = 0

    @classmethod
    def from_bot(cls, bot):
        base_health = 90 + (bot.spirit * 2)
        return cls(
            bot=bot,
            health=base_health,
            power=bot.power,
            defense=bot.defense,
            agility=bot.agility,
            spirit=bot.spirit,
            strategy=bot.strategy,
        )
