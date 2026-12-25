"""Progress, milestones and learning hints.

UX goals: REWARDING / MOTIVATING (milestones with a sound + message)
and LEARNABILITY (short context tips that disappear once you did the thing).
"""

MILESTONES = [(1, 'First block placed - you are a builder!'),
              (10, '10 blocks placed - nice start!'),
              (50, '50 blocks placed - a real architect!'),
              (200, '200 blocks placed - master builder!'),
              (1000, '1000 blocks! Legendary creator!')]

# (flag that marks the tip as done, text shown until then)
TIPS = [
    ('moved', 'Tip: move with W A S D and look around with the mouse'),
    ('broke', 'Tip: you are in BREAK mode - left-click a block to remove it'),
    ('switched', 'Tip: press TAB (or right-click) to switch to BUILD mode'),
    ('placed', 'Tip: in BUILD mode, left-click places the selected block'),
    ('selected', 'Tip: press keys 1-7 or scroll the mouse wheel to change block'),
    ('structure', 'Tip: press G to build a ready-made structure (V changes it)'),
    ('undone', 'Tip: made a mistake? Press Ctrl+Z to undo'),
]


class Stats:
    def __init__(self, app):
        self.app = app
        self.placed = 0
        self.broken = 0
        self.flags = {}

    def on_place(self, n=1):
        before = self.placed
        self.placed += n
        self.flags['placed'] = True
        for limit, text in MILESTONES:
            if before < limit <= self.placed:
                self.app.hud.toast(text, 'win')
                self.app.audio.play('win')

    def on_break(self):
        self.broken += 1
        self.flags['broke'] = True

    def current_tip(self):
        for flag, text in TIPS:
            if not self.flags.get(flag):
                return text
        return None
