import uuid
from pathlib import Path
class Card:
    def __init__(self):
        self.name = ""
        self.manacost = ""
        self.type = ""
        self.subtypes = ""
        self.oracle_text = ""
        self.pt = ""
        self.rarity = ""
        self.transforming = False
        self.side = 0
        self.back_text = ""

    def __str__(self):
        return f"name: {card.name}, manacost: {card.manacost}, type: {card.type}, subtypes: {card.subtypes}, oracle text: {card.oracle_text}"

print("Input a folder containing XML files.")
folderpath = input(">").replace("\"", "")
print("""Input image location:""")
image_locations = ["Images", "Cube 2 Images"]
for i in range(0, len(image_locations)):
    print(f"{i}: {image_locations[i]}")
location_index = ""
while not location_index.isdigit():
    location_index = input(">")
location_index = int(location_index)
if location_index >= len(image_locations):
    location_index = 0

cards = []
cards_side2 = []
directory = Path(folderpath)
for file_path in directory.glob("*.xml"):
    file = open(file_path, errors="ignore")
    filetext = file.read()
    for new_card in filetext.split("<card>")[1:]:
        print("new card")
        card = Card()
        card.name = new_card.split("<name>")[1].split("</name>")[0].replace("&apos;", "").replace("Ã©", "é").replace("&amp;", "")
        if len([card2 for card2 in cards if card2.name == card.name]) > 0 and "<token>1" in filetext:
            newcardnum = 1
            if card.name[-1:].isdigit():
                newcardnum = int(card.name[-1:])
                newcardnum += 1
                card.name = card.name[:-1]
            card.name = card.name+str(newcardnum)
        if "<manacost>" in new_card:
            card.manacost = new_card.split("<manacost>")[1].split("</manacost>")[0]
        if "<set rarity=" in new_card:
            card.rarity = new_card.split("<set rarity=\"")[1].split("\">")[0]
        card.oracle_text = new_card.split("<text>")[1].split("</text>")[0].replace("â€™", "'").replace("â€œ", "\\\"").replace("â€œ", "\\\"").replace("â€”", "—").replace("â€ ", "\\\"")
        types = new_card.split("<type>")[1].split("</type>")[0].split()
        card.exact_type_line = types
        if "//" in types:
            card.transforming = True
            if not card.rarity == "":
                if "-" not in types:
                    card.type = " ".join(types)
                else:
                    card.type = " ".join(types[:(types.index("-"))])
                    card.subtypes = " ".join(types[:(types.index("//"))][(types.index("-") + 1):])
            else:
                card.side = 1
                if "-" not in types:
                    card.type = " ".join(types)
                else:
                    card.type = " ".join(types[(types.index("//") + 1):][:(types.index("-"))])
                    card.subtypes = " ".join(types[(types.index("//") + 1):][(types.index("-") + 1):])
        elif "-" in types:
            card.type = " ".join(types[:(types.index("-"))])
            card.subtypes = " ".join(types[(types.index("-")+1):])
            if "transform" in card.oracle_text:
                card.transforming = True
                if card.rarity == "":
                    card.side = 1
        else:
            card.type = " ".join(types)
        if "<pt>" in new_card:
            card.pt = new_card.split("<pt>")[1].replace(" ", "").split("</pt>")[0]
        print(card)
        if card.side == 1:
            cards_side2.append(card)
        else:
            cards.append(card)
fulltext = """[Settings]
{
    "name": "room test",
    "colorBalance": false,
    "cardBack": "https://lh3.googleusercontent.com/d/1p6BQ9NAWpVMY8vPDJjhU2kvC98-P9joA"
}
[CustomCards]
[\n"""
def get_card_as_string(card):
    colors = []
    colors = list(
        dict.fromkeys([color for color in card.manacost if (not color.isdigit() and color not in ["/", " "])]))
    colortext = "\",\n            \"".join(colors)
    if card.pt != "":
        pt = f""",
            "power": "{card.pt.split("/")[0]}",
            "toughness": \"{card.pt.split("/")[1]}\""""
    else:
        pt = ""
    if "Room" in card.subtypes:
        layout = f"""
            "layout": "split","""
    else:
        layout = ""
    oracletext = card.oracle_text.replace("\n", "\\n")
    subtype_text = ""
    if card.subtypes != "":
        subtype_text = "\n            \"subtypes\": ["
        for subtype in card.subtypes.split():
            subtype_text = subtype_text + f"\n             \"{subtype}\""
            if subtype != card.subtypes.split()[len(card.subtypes.split()) - 1]:
                subtype_text = subtype_text + ","
        subtype_text = subtype_text + "\n            ],"
    return f"""
        {{
            "id": "{uuid.uuid4()}",
            "name": "{card.name}",
            "mana_cost": "{card.manacost}",
            "type": "{card.type}",{subtype_text}
            "image": "https://raw.githubusercontent.com/apokef1sh/YIPEEE_cube/main/{image_locations[location_index]}/{card.name.replace(" ", "%20").replace(",", "")}.png",
            "colors": [
                "{colortext}"
            ],
            "set": "YPE",{layout}{card.back_text}
            "oracle_text": \"{oracletext}\"{pt}
        }}"""
for card in cards:
    if card.transforming:
        if len(cards_side2) > 0:
            card.back_text = f"""
            "back": {get_card_as_string(cards_side2[0])},"""
            del cards_side2[0]
    fulltext = fulltext + get_card_as_string(card)
    if not cards[len(cards)-1] == card:
        fulltext = fulltext + ","
fulltext = fulltext + """\n]
[Mythic(1)]\n"""
for card in cards:
    if "Token" not in card.type and card.rarity == "mythic":
        fulltext = fulltext +f"4 {card.name}\n"
fulltext = fulltext + """[Rare(3)]\n"""
for card in cards:
    if "Token" not in card.type and card.rarity == "rare":
        fulltext = fulltext +f"4 {card.name}\n"
fulltext = fulltext + """[Land(2)]\n"""
for card in cards:
    if "Token" not in card.type and "Land" in card.type and card.rarity in ["uncommon", "common"]:
        fulltext = fulltext +f"4 {card.name}\n"
fulltext = fulltext + """[Uncommon(5)]\n"""
for card in cards:
    if "Token" not in card.type and "Land" not in card.type and card.rarity == "uncommon":
        fulltext = fulltext +f"4 {card.name}\n"
fulltext = fulltext + """[Common(5)]\n"""
for card in cards:
    if "Token" not in card.type and "Land" not in card.type and card.rarity == "common":
        fulltext = fulltext +f"4 {card.name}\n"
# print(fulltext)
with open("draftmanceroutput.txt", "w", encoding="utf-8") as draftmancerfile:
    draftmancerfile.write(fulltext)
    pass
input("here you can copy it now")