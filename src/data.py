"""What Manorath sells, as the client listed it.

Every material (MOC) has the same five product groups; only the metal changes
(client, 2026-12-14). `ramp`: the colours a surface goes through from shadow
to highlight in the drawings (dark → light, 6 stops). `bg`, `bg2`: the light
tinted background the products sit on.
"""

GROUPS = [
    ('pipe', 'Pipe', ['Round', 'Square', 'Hexagonal']),
    ('fittings', 'Pipe Fittings', ['Elbow', 'Tee', 'Flange', 'Nut-Bolt']),
    ('angles', 'Angles & Channels', ['Equal Angle', 'Unequal Angle', 'L-Angle', 'Channel']),
    ('sheets', 'Sheets & Plates', ['Sheet', 'Coil', 'Patta (Flat Strip)', 'Patti', 'Chequered Plate', 'Perforated Sheet']),
    ('bars', 'Bars', ['Round', 'Square', 'Flat', 'Hexagonal']),
]

MATERIALS = [
    dict(key='ss', code='S.S.', name='Stainless Steel',
         ramp=['#2f353d', '#5d6670', '#98a1ab', '#cdd3d9', '#eef1f4', '#ffffff'],
         bg='#eef2f6', bg2='#dde4ec'),
    dict(key='ms', code='M.S.', name='Mild Steel',
         ramp=['#2c3137', '#474e57', '#656d77', '#858d97', '#a8afb8', '#d0d5db'],
         bg='#e9e8e5', bg2='#d6d4cf'),
]

# Listed at the end of the products, not in the switch (client, 2026-12-18).
ALSO = [
    dict(key='al', name='Aluminium', use='Sheet and coil for fabrication, HVAC ducting and panels', ramp=['#7d848b', '#9aa1a8', '#b7bdc3', '#d0d5d9', '#e5e8eb', '#f7f8f9']),
    dict(key='cu', name='Copper + Brass', use='Copper for water and gas lines, brass for valves and fittings', ramp=['#4a1d0d', '#7c3416', '#ad5426', '#d47c45', '#efa56c', '#ffd8b0'],
         ramp2=['#3d2a0a', '#6e5016', '#a07a26', '#cba444', '#ead07a', '#fff3c8']),
    dict(key='ni', use='Chemical, marine and process piping', name='Monel + Nickel + Hastelloy + Phosphor Bronze', ramp=['#3e3a34', '#6b665d', '#968f84', '#bdb7ab', '#ddd8ce', '#f8f5ee']),
]

STEPS = ['Send your list', 'We source it', 'Checked to spec', 'You get a quote', 'Delivered to site']
