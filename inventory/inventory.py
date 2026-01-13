# inventory/inventory.py
class Inventory:
    def __init__(self):
        self.items = []
        self.equipped = None

    def add(self, item):
        if len(self.items) < 5:
            self.items.append(item)

    def to_dict(self):
        return {
            "items": [{"name": i.name, "type": i.type} for i in self.items]
        }

    def from_dict(self, data):
        from inventory.item import Item
        self.items = [Item(i["name"], i["type"]) for i in data.get("items", [])]
