"""What Manorath sells, exactly as the client listed it (2026-12-10), and how they work.

Both portfolios have the same five groups; only the names change.
"""

PORTFOLIOS = {
    'ss': {
        'name': 'Stainless Steel',
        'short': 'S.S.',
        'groups': [
            ('pipe', 'S.S. Pipe', ['Round', 'Square', 'Hexagonal']),
            ('fittings', 'S.S. Pipe Fittings', ['Elbow', 'Tee', 'Flange', 'Nut-Bolt']),
            ('angles', 'Angles & Channels', ['Equal Angle', 'Unequal Angle', 'L-Angle', 'Channel']),
            ('sheets', 'Sheets & Plates', ['Sheet', 'Coil', 'Patta (Flat Strip)', 'Patti', 'Chequered Plate', 'Perforated Sheet']),
            ('bars', 'S.S. Bars', ['Round', 'Square', 'Flat', 'Hexagonal']),
        ],
    },
    'ms': {
        'name': 'Mild Steel',
        'short': 'M.S.',
        'groups': [
            ('pipe', 'M.S. Pipe', ['Round', 'Square', 'Hexagonal']),
            ('fittings', 'M.S. Fittings', ['Elbow', 'Tee', 'Flange', 'Nut-Bolt']),
            ('angles', 'M.S. Angles & Channels', ['Equal Angle', 'Unequal Angle', 'L-Angle', 'Channel']),
            ('sheets', 'M.S. Sheets & Plates', ['Sheet', 'Coil', 'Patta', 'Patti', 'Chequered Plate', 'Perforated Sheet']),
            ('bars', 'M.S. Bars', ['Round', 'Square', 'Flat', 'Hexagonal']),
        ],
    },
}

STEPS = ['Send your list', 'We source it', 'Checked to spec', 'You get a quote', 'Delivered to site']
