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
         ramp=['#15181c', '#262b31', '#363c44', '#4a515b', '#636c77', '#8d97a3'],
         bg='#e9e8e5', bg2='#d6d4cf'),
    dict(key='al', code='Al', name='Aluminium',
         ramp=['#7d848b', '#9aa1a8', '#b7bdc3', '#d0d5d9', '#e5e8eb', '#f7f8f9'],
         bg='#f3f5f7', bg2='#e3e8ec'),
    dict(key='cu', code='Cu · Brass', name='Copper + Brass',
         ramp=['#4a1d0d', '#7c3416', '#ad5426', '#d47c45', '#efa56c', '#ffd8b0'],
         bg='#f8f0e7', bg2='#efdfcd'),
    dict(key='ni', code='Monel & co.', name='Monel + Nickel + Hastelloy + Phosphor Bronze',
         ramp=['#3e3a34', '#6b665d', '#968f84', '#bdb7ab', '#ddd8ce', '#f8f5ee'],
         bg='#f2f0eb', bg2='#e4e0d7'),
]

STEPS = ['Send your list', 'We source it', 'Checked to spec', 'You get a quote', 'Delivered to site']
