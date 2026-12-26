"""Common part ownership for the offline renderer and the pit wheel stands."""
def stays_on_axle(name):
    return name.startswith(('Ventilated disc ', 'Disc • bobbin', 'Brake duct • vent',
                            'Stub axle • hollow end ', 'Axle • thread ', 'Hub bore'))
