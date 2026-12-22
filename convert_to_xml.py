import json

class Card:
    def __init__(self):
        self.name = ""
        self.manacost = ""
        self.maintype = ""
        self.type = ""
        self.oracle_text = ""
        self.pt = ""
        self.side = "front"
        self.colors = ""
        self.image = ""
        self.transform = ""

    def __str__(self):
        return f"name: {card.name}, manacost: {card.manacost}, type: {card.type}, subtypes: {card.subtypes}, oracle text: {card.oracle_text}"

def get_card_from_json(jsontext: dict):
    card = Card()
    card.name = jsontext["name"].replace("&", "&amp;").replace("Ã©", "é")
    card.manacost = jsontext["mana_cost"].replace("{", "").replace("}", "")
    cardtypes = jsontext["type"].split(" ")
    card.maintype = cardtypes[-1]
    subtypes = ""
    if "subtypes" in jsontext.keys():
        subtypes = " ".join(jsontext["subtypes"])
        card.type = " ".join(cardtypes) + " - " + subtypes
    else:
        card.type = " ".join(cardtypes)
    if "power" in jsontext.keys():
        card.pt = jsontext["power"]+"/"+jsontext["toughness"]
    else:
        card.pt = ""
    if "colors" in jsontext.keys():
        card.colors = "".join(jsontext["colors"])
    card.image = jsontext["image"].replace("Ã©", "é")
    card.oracle_text = jsontext["oracle_text"].replace("&", "&amp;").replace("Ã¢â‚¬Â¢", "•").replace("â€™", "'").replace("â€œ", "\\\"").replace("Ã¢â‚¬", "\\\"").replace("â€”", "—").replace("â€ ", "\\\"")
    if "back" in jsontext.keys():
        card.transform = jsontext["back"]["name"]
        print(card.transform)
    return card

while True:
    print("Input location of draftmancer file.")
    filepath = input(">").replace("\"", "")
    print("""Input cube name:""")
    cube_names = [("Yipeee Cube 1: The Beginning", "YPE"), ("Yipeee Cube 2: Cube, Japan", "YP2")]
    for i in range(0, len(cube_names)):
        print(f"{i}: {cube_names[i][0]}")
    name_index = ""
    while not name_index.isdigit():
        name_index = input(">")
    name_index = int(name_index)
    if name_index >= len(cube_names):
        name_index = 0
    file = open(filepath, errors="ignore")
    filetext = file.read()
    if "[MainSlot]" in filetext:
        prompt = filetext.split("[CustomCards]")[1].split("[MainSlot]")[0]
    else:
        prompt = filetext.split("[CustomCards]")[1].split("[Mythic(1)]")[0]
    #prompt = prompt.replace("\n", "").replace("  ", "")
    print(prompt)
    jsonprompt = json.loads(prompt)
    #jsonprompt = json.load(file)
    cards = []
    for jsoncard in jsonprompt:
        card = get_card_from_json(jsoncard)
        cards.append(card)
        if card.transform != "":
            cardback = get_card_from_json(jsoncard["back"])
            cardback.side = "back"
            cardback.transform = card.name
            cards.append(cardback)
    cards = list(sorted(cards, key=lambda x: "Token" in x.type))
    fulltext = f"""<?xml version="1.0" encoding="UTF-8"?>
<cockatrice_carddatabase version="4">
  <sets>
    <set>
      <name>{cube_names[name_index][1]}</name>
      <longname>{cube_names[name_index][0]}</longname>
      <settype>Custom</settype>
    </set>
  </sets>
  <cards>"""
    tokentime = False
    for card in cards:
        cmc = 0
        if card.manacost != "":
            if card.manacost[0].isdigit():
                cmc += int(card.manacost[0])
                cmc -= 1
            cmc += len(card.manacost)
        if card.transform != "":
            transform = "\n          <related attach=\"transform\">"+card.transform+"</related>"
        else:
            transform = ""
        if "Token" not in card.type:
            setrarity = " rarity=\"common\""
            tokentext = ""
            layout = "normal"
        else:
            setrarity = ""
            tokentext = """
          <token>1</token>"""
            layout = "token"
            if not tokentime:
                tokentime = True
                fulltext = fulltext + """
                
        <!-->Tokens</-->
"""
        if "Room" in card.type or "Hunt" in card.type and not "Hunter" in card.type:
            orientation = """
          <landscapeOrientation>1</landscapeOrientation>"""
        else:
            orientation = ""


        cardtext = f"""
        <card>
          <name>{card.name}</name>
          <prop>
            <layout>{layout}</layout>
            <colors>{card.colors}</colors>
            <manacost>{card.manacost}</manacost>
            <cmc>{cmc}</cmc>
            <type>{card.type}</type>
            <maintype>{card.maintype}</maintype>
            <pt>{card.pt}</pt>
            <side>{card.side}</side>
            <coloridentity>{card.colors}</coloridentity>
          </prop>
          <set{setrarity} picURL="{card.image}">{cube_names[name_index][1]}</set>{transform}{orientation}{tokentext}
          <tablerow>2</tablerow>
          <text>{card.oracle_text}</text>
        </card>"""
        fulltext = fulltext + cardtext
    fulltext = fulltext + """
  </cards>
</cockatrice_carddatabase>"""
    print(fulltext)
    filename = cube_names[i][0].replace(":", "")
    with open(f"{filename}.xml", "w", encoding="utf-8") as xmlfile:
        xmlfile.write(fulltext)
        pass
    input("check em out")

