"""The parts of a country that a map draws apart, because they lie far from the rest. They are boxes: west, south, east, north, in degrees. A box
whose west is greater than its east crosses the date line. A country is here when its boxes make the rest of the map at least 1.3 times as large."""

UNITED_STATES = [[172, 51, -129.5, 72], [-179, 18, -154, 29]]  # Alaska, Hawaii

INSETS: dict[str, list[list[float]]] = {
    'AU': [[158.5, -55, 159.5, -54]],  # Macquarie Island
    'BQ': [[-63.5, 17.3, -62.8, 17.8]],  # Saba and Saint Eustatius
    'CR': [[-87.3, 5.3, -86.8, 5.8]],  # Cocos Island
    'EC': [[-92.2, -1.7, -89, 1.9]],  # the Galapagos Islands
    'ES': [[-18.5, 27.4, -13.2, 29.6]],  # the Canary Islands
    'GQ': [[5.4, -1.7, 5.9, -1.2]],  # Annobon
    'JP': [[122.7, 24, 131.6, 28.7], [140.8, 24, 142.6, 27.9]],  # Okinawa with the islands near it, the Ogasawara Islands
    'MU': [[56.3, -10.6, 56.8, -10.1], [63.2, -19.9, 63.7, -19.5]],  # Agalega, Rodrigues
    'PT': [[-31.6, 36.7, -24.8, 40], [-17.5, 32.2, -16, 33.3]],  # the Azores, Madeira
    'US': UNITED_STATES,
    'VE': [[-63.8, 15.5, -63.5, 15.9]],  # the Isla de Aves
    'ZA': [[37.3, -47.2, 38.2, -46.4]],  # the Prince Edward Islands
}


def is_in(box: list[float], place) -> bool:
    west, south, east, north = box
    x, y = place
    return south <= y <= north and (west <= x <= east if west <= east else x >= west or x <= east)


def faults_of(boxes: list[list[float]], features: list[dict]) -> list[str]:
    """A box holds land, and never a part of an outline only."""
    outlines = [polygon[0] for f in features if f['properties']['type'] != 'city' for polygon in f['geometry']['coordinates']]
    faults = []
    for box in boxes:
        held = [sum(is_in(box, place) for place in ring) for ring in outlines]
        if not any(held):
            faults.append(f'the box {box} is empty')
        if any(0 < count < len(ring) for count, ring in zip(held, outlines)):
            faults.append(f'the box {box} cuts an outline in two')
    return faults
