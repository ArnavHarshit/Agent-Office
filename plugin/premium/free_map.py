# Which free (CC0) model stands in for each Synty POLYGON Office name the premium office asks for.
# Used by free_to_gltf.py. The app places pieces by Synty name at Synty sizes, so every rule says
# how big the stand-in must be (metres) and how it sits on its pivot:
#   floor: covers x 0..w and z 0..d (glTF axes), top at y 0      (B:Floor_*, B:Ceiling_*)
#   wall:  spans x 0..w, height h, thickness d toward +z         (B:Wall_*, B:FeatureWall_*)
#   prop:  base centred on the origin, front facing +z           (everything else)
# size: [w, h, d]; a 0 keeps the model's own proportion on that axis (uniform scale from the others).
# color: one flat colour for every non-glass material; tint: {kenney material name: colour}.
# Names that match no rule are left out: the app shows nothing there (small desk clutter, ducting, signs).
import re

# Ultimate Modular Men/Women (Quaternius) outfits standing in for the Synty office staff.
CHARACTERS = {
    'SK_Chr_Boss_Female_01': ('women', 'Formal'), 'SK_Chr_Boss_Male_01': ('men', 'Suit'),
    'SK_Chr_Business_Female_01': ('women', 'Suit'), 'SK_Chr_Business_Female_02': ('women', 'Formal'),
    'SK_Chr_Business_Female_03': ('women', 'Casual'), 'SK_Chr_Business_Female_04': ('women', 'Suit'),
    'SK_Chr_Business_Male_01': ('men', 'Suit'), 'SK_Chr_Business_Male_02': ('men', 'Casual2'),
    'SK_Chr_Business_Male_03': ('men', 'Casual'), 'SK_Chr_Business_Male_04': ('men', 'Suit'),
    'SK_Chr_Cleaner_Female_01': ('women', 'Worker'), 'SK_Chr_Cleaner_Male_01': ('men', 'Worker'),
    'SK_Chr_Developer_Female_01': ('women', 'Casual'), 'SK_Chr_Developer_Female_02': ('women', 'Punk'),
    'SK_Chr_Developer_Male_01': ('men', 'Casual'), 'SK_Chr_Developer_Male_02': ('men', 'Casual2'),
    'SK_Chr_Security_Female_01': ('women', 'Soldier'), 'SK_Chr_Security_Male_01': ('men', 'Swat'),
}

# Quaternius bone -> Synty bone. The app looks bones up by these Synty names, and the Mixamo
# retarget (mixamo_to_synty.py) writes its tracks for them.
BONES = {'Hips': 'Pelvis', 'Abdomen': 'spine_01', 'Torso': 'spine_02', 'Chest': 'spine_03', 'Neck': 'neck_01', 'Head': 'head'}
for side, s in (('L', 'l'), ('R', 'r')):
    S = s.upper()
    BONES.update({
        f'Shoulder.{side}': f'clavicle_{s}', f'UpperArm.{side}': f'UpperArm_{S}', f'LowerArm.{side}': f'lowerarm_{s}', f'Hand.{side}': f'Hand_{S}',
        f'UpperLeg.{side}': f'Thigh_{S}', f'LowerLeg.{side}': f'calf_{s}', f'Foot.{side}': f'Foot_{S}', f'Foot.{side}_end': f'ball_{s}',
        f'Thumb2.{side}': f'thumb_01_{s}', f'Thumb3.{side}': f'thumb_02_{s}',
        f'Index2.{side}': f'indexFinger_01_{s}', f'Index3.{side}': f'indexFinger_02_{s}', f'Index4.{side}': f'indexFinger_03_{s}',
        f'Middle2.{side}': f'finger_01_{s}', f'Middle3.{side}': f'finger_02_{s}', f'Middle4.{side}': f'finger_03_{s}',
    })

WHITE, OFFWHITE, DARK, BRICK = '#ecebe6', '#d8d4cc', '#2b2e33', '#9b5a45'
P = 'prop'
RULES = [
    # ---------------------------------------------------------------- building shell
    (r'^SM_Bld_Floor_Grass', 'floorFull', 'floor', [2.5, 0.05, 2.5], {'color': '#5f8f3e'}),
    (r'^SM_Bld_Floor_Concrete', 'floorFull', 'floor', [2.5, 0.05, 2.5], {'color': '#9b9a95'}),
    (r'^SM_Bld_Floor_Carpet', 'floorFull', 'floor', [2.5, 0.05, 2.5], {'color': '#5d6678'}),
    (r'^SM_Bld_Floor_Tiles', 'floorFull', 'floor', [2.5, 0.05, 2.5], {'color': '#dcd8d0'}),
    (r'^SM_Bld_Floor_Panel', 'floorFull', 'floor', [2.5, 0.05, 2.5], {'color': '#8c919a'}),
    (r'^SM_Bld_Floor_', 'floorFull', 'floor', [2.5, 0.05, 2.5], {}),
    (r'^SM_Bld_Ceiling_Panel_Light', 'lampSquareCeiling', P, [0.6, 0.12, 0.6], {}),
    (r'^SM_Bld_Ceiling_(0|Panel_0)', 'floorFull', 'floor', [2.5, 0.04, 2.5], {'color': OFFWHITE}),
    (r'^SM_Bld_Wall_Glass_Large_Door', 'wallDoorwayWide', 'wall', [5.0, 3.0, 0.15], {'glass': True}),
    (r'^SM_Bld_Wall_Glass_Large', 'wallWindowSlide', 'wall', [5.0, 3.0, 0.15], {}),
    (r'^SM_Bld_Wall_Glass_Door', 'wallDoorway', 'wall', [2.5, 3.0, 0.15], {'tint': {'_defaultMat': '#cfd8df'}}),
    (r'^SM_Bld_Wall_Glass_01', 'wallWindowSlide', 'wall', [2.5, 3.0, 0.15], {}),
    (r'^SM_Bld_Wall_Brick_Door_Large', 'wallDoorwayWide', 'wall', [5.0, 3.0, 0.2], {'tint': {'_defaultMat': BRICK}}),
    (r'^SM_Bld_Wall_Brick_Window_03', 'wallWindow', 'wall', [5.0, 3.0, 0.2], {'tint': {'_defaultMat': BRICK}}),
    (r'^SM_Bld_Wall_Brick_Window', 'wallWindow', 'wall', [2.5, 3.0, 0.2], {'tint': {'_defaultMat': BRICK}}),
    (r'^SM_Bld_Wall_Brick_(Door|Elevator)', 'wallDoorway', 'wall', [2.5, 3.0, 0.2], {'tint': {'_defaultMat': BRICK}}),
    (r'^SM_Bld_Wall_Brick', 'wall', 'wall', [2.5, 3.0, 0.2], {'tint': {'_defaultMat': BRICK}}),
    (r'^SM_Bld_Wall_\w+_Door_Large', 'wallDoorwayWide', 'wall', [5.0, 3.0, 0.15], {'tint': {'_defaultMat': WHITE}}),
    (r'^SM_Bld_Wall_\w+_Window_03', 'wallWindow', 'wall', [5.0, 3.0, 0.15], {'tint': {'_defaultMat': WHITE}}),
    (r'^SM_Bld_Wall_\w+_Window', 'wallWindow', 'wall', [2.5, 3.0, 0.15], {'tint': {'_defaultMat': WHITE}}),
    (r'^SM_Bld_Wall_\w+_(Door|Elevator)_01', 'wallDoorway', 'wall', [2.5, 3.0, 0.15], {'tint': {'_defaultMat': WHITE}}),
    (r'^SM_Bld_Wall_(Blank|Trim|Baseboard)', 'wall', 'wall', [2.5, 3.0, 0.15], {'tint': {'_defaultMat': WHITE}}),
    (r'^SM_Bld_FeatureWall', 'paneling', 'wall', [2.5, 3.0, 0.08], {}),
    (r'^SM_Bld_Pillar', 'wallCorner', P, [0.35, 3.0, 0.35], {'color': OFFWHITE}),
    # ---------------------------------------------------------------- desks, tables, seating
    (r'^SM_Prop_Desk_Standing', 'desk', P, [1.6, 1.05, 0.8], {}),
    (r'^SM_Prop_Desk_(0\d|Treadmill)', 'desk', P, [1.8, 0.75, 0.85], {}),
    (r'^SM_Prop_Table_Drafting', 'desk', P, [1.4, 0.9, 0.8], {}),
    (r'^SM_Prop_Table_Conference', 'table', P, [3.6, 0.75, 1.4], {}),
    (r'^SM_Prop_Table_Round', 'tableRound', P, [1.2, 0.75, 1.2], {}),
    (r'^SM_Prop_Table_0', 'table', P, [1.6, 0.75, 0.9], {}),
    (r'^SM_Prop_CoffeeTable', 'tableCoffee', P, [1.1, 0.42, 0.6], {}),
    (r'^SM_Prop_Chair_BeanBag', 'pillow', P, [0.8, 0.6, 0.8], {'color': '#c0603a'}),
    (r'^SM_Prop_Chair_(0[1256]|1[01])', 'chairDesk', P, [0, 1.05, 0], {}),
    (r'^SM_Prop_Chair_', 'chairModernCushion', P, [0, 0.9, 0], {}),
    (r'^SM_Prop_(Benchseat|Outdoor_Seat)', 'benchCushion', P, [1.6, 0.45, 0.5], {}),
    (r'^SM_Prop_Couch_0[56]', 'loungeDesignSofa', P, [2.0, 0.85, 0.9], {}),
    (r'^SM_Prop_Couch_', 'loungeSofa', P, [2.0, 0.85, 0.9], {}),
    (r'^SM_Prop_FootRest', 'loungeSofaOttoman', P, [0.6, 0.4, 0.6], {}),
    # ---------------------------------------------------------------- computers
    (r'^SM_Prop_Computer_Monitor_(Double|Triple)', 'computerScreen', P, [1.1, 0.45, 0.2], {}),
    (r'^SM_Prop_Computer_Monitor_Curved', 'computerScreen', P, [0.75, 0.45, 0.2], {}),
    (r'^SM_Prop_(Computer_Monitor_0|Computer_Setup)', 'computerScreen', P, [0.6, 0.45, 0.18], {}),
    (r'^SM_Prop_Monitor_Crt', 'televisionVintage', P, [0, 0.4, 0], {}),
    (r'^SM_Prop_Computer_Keyboard', 'computerKeyboard', P, [0.45, 0.03, 0.15], {}),
    (r'^SM_Prop_Computer_Mouse_', 'computerMouse', P, [0.06, 0.04, 0.1], {}),
    (r'^SM_Prop_Computer_Mousepad', 'rugRectangle', P, [0.26, 0.005, 0.21], {'color': DARK}),
    (r'^SM_Prop_Computer_Tower', 'speaker', P, [0.2, 0.45, 0.45], {'color': DARK}),
    (r'^SM_Prop_Laptop_', 'laptop', P, [0.34, 0, 0], {}),
    (r'^SM_Prop_(Speaker_|Radio_)', 'speakerSmall', P, [0, 0.22, 0], {}),
    (r'^SM_Prop_(Desklamp|DeskLamp)', 'lampRoundTable', P, [0, 0.45, 0], {}),
    (r'^SM_Prop_Light_', 'lampSquareCeiling', P, [0.5, 0.15, 0.5], {}),
    (r'^SM_Prop_(TV_Wall|Rolling_TV)', 'televisionModern', P, [1.6, 0.95, 0.1], {}),
    (r'^SM_Prop_Server_Cabinet', 'bookcaseClosedDoors', P, [0.8, 2.0, 1.0], {'color': DARK}),
    (r'^SM_Prop_(Printer_01|Printer_Mini|FaxMachine)', 'washer', P, [0.5, 0.35, 0.45], {'color': '#c9cbcd'}),
    (r'^SM_Prop_Photocopier', 'washer', P, [0.7, 1.1, 0.65], {'color': '#c9cbcd'}),
    # ---------------------------------------------------------------- storage, plants, decor
    (r'^SM_Prop_Shelf_Wall', 'bookcaseOpenLow', P, [1.0, 0.4, 0.25], {}),
    (r'^SM_Prop_Shelf_0', 'bookcaseOpen', P, [1.0, 2.0, 0.4], {}),
    (r'^SM_Prop_Cabinets_', 'sideTableDrawers', P, [0.9, 0.75, 0.5], {}),
    (r'^SM_Prop_Book_Group', 'books', P, [0, 0.22, 0], {}),
    (r'^SM_Prop_(Plant_11|Plant_Flowers|Flowers_)', 'plantSmall2', P, [0, 0.35, 0], {}),
    (r'^SM_Prop_(Plant_|Tree_Round|Small_Hedge)', 'pottedPlant', P, [0, 1.3, 0], {}),
    (r'^SM_Prop_Trashbin', 'trashcan', P, [0, 0.9, 0], {}),
    (r'^SM_Prop_Bin_', 'trashcan', P, [0, 0.45, 0], {}),
    (r'^SM_Prop_Rug_', 'rugRectangle', P, [2.4, 0.01, 1.6], {}),
    (r'^SM_Prop_CeilingFan', 'ceilingFan', P, [0, 0.4, 0], {}),
    (r'^SM_Prop_CoatRack', 'coatRackStanding', P, [0, 1.8, 0], {}),
    (r'^SM_Prop_CardboardBox_Stack', 'cardboardBoxClosed', P, [0.7, 1.0, 0.6], {}),
    (r'^SM_Prop_(CardboardBox_|Box_01)', 'cardboardBoxClosed', P, [0, 0.4, 0], {}),
    (r'^SM_Prop_(Whiteboard|ProjectorScreen)', 'paneling', P, [1.8, 1.1, 0.04], {'color': WHITE}),
    (r'^SM_Prop_(Blackboard|Darkboard)', 'paneling', P, [1.8, 1.1, 0.04], {'color': '#2f3b35'}),
    (r'^SM_Prop_(CorkBoard|Presentation_Chart)', 'paneling', P, [1.2, 0.9, 0.04], {'color': '#b98a5a'}),
    (r'^SM_Prop_(Poster|WallDressing|Employee_Wall)', 'paneling', P, [0.7, 0.95, 0.02], {'color': '#3f6fa8'}),
    (r'^SM_Prop_CubicalWall_Tall_01_Half', 'paneling', P, [1.0, 1.6, 0.06], {'color': '#7e8794'}),
    (r'^SM_Prop_CubicalWall_Tall', 'paneling', P, [2.0, 1.6, 0.06], {'color': '#7e8794'}),
    (r'^SM_Prop_CubicalWall_01_Half', 'paneling', P, [1.0, 1.2, 0.06], {'color': '#7e8794'}),
    (r'^SM_Prop_CubicalWall_01', 'paneling', P, [2.0, 1.2, 0.06], {'color': '#7e8794'}),
    (r'^SM_Prop_CubicalWall_Pillar_Tall', 'wallCorner', P, [0.08, 1.6, 0.08], {'color': '#5c6470'}),
    (r'^SM_Prop_CubicalWall_Pillar', 'wallCorner', P, [0.08, 1.2, 0.08], {'color': '#5c6470'}),
    (r'^SM_Prop_Divider', 'paneling', P, [1.6, 1.6, 0.05], {'color': '#7e8794'}),
    # ---------------------------------------------------------------- kitchen, restrooms
    (r'^SM_Prop_Kitchen_CounterSink', 'kitchenSink', P, [1.0, 0.95, 0.6], {}),
    (r'^SM_Prop_Kitchen_Counter', 'kitchenCabinet', P, [1.0, 0.95, 0.6], {}),
    (r'^SM_Prop_Kitchen_Cabinet', 'kitchenCabinetUpper', P, [1.0, 0.7, 0.35], {}),
    (r'^SM_Prop_Sink_01', 'kitchenSink', P, [1.0, 0.95, 0.6], {}),
    (r'^SM_Prop_MiniFridge', 'kitchenFridgeSmall', P, [0, 0.8, 0], {}),
    (r'^SM_Prop_Fridge', 'kitchenFridgeLarge', P, [0, 1.9, 0], {}),
    (r'^SM_Prop_VendingMachine', 'kitchenFridgeLarge', P, [1.0, 1.9, 0.8], {'tint': {'metal': '#b8322e'}}),
    (r'^SM_Prop_WaterCooler', 'kitchenFridgeSmall', P, [0.35, 1.2, 0.35], {'tint': {'metal': '#9fc7e8'}}),
    (r'^SM_Prop_CoffeeMachine', 'kitchenCoffeeMachine', P, [0, 0.4, 0], {}),
    (r'^SM_Prop_Microwave', 'kitchenMicrowave', P, [0, 0.3, 0], {}),
    (r'^SM_Prop_(Kettle_01$|Toaster)', 'toaster', P, [0, 0.2, 0], {}),
    (r'^SM_Prop_Blender', 'kitchenBlender', P, [0, 0.35, 0], {}),
    (r'^SM_Prop_Bathroom_Sink', 'bathroomSink', P, [0, 0.9, 0], {}),
    (r'^SM_Prop_Bathroom_Mirror', 'bathroomMirror', P, [0, 0.8, 0], {}),
    (r'^SM_Prop_Toilet_01', 'toilet', P, [0, 0.8, 0], {}),
    # ---------------------------------------------------------------- game room
    (r'^SM_Prop_PoolTable', 'table', P, [2.4, 0.8, 1.3], {'color': '#2f7a46'}),
    (r'^SM_Prop_TableFootball_01', 'table', P, [1.4, 0.9, 0.75], {'color': '#8b5a2b'}),
    (r'^SM_Prop_TableTennis_01', 'table', P, [2.7, 0.76, 1.5], {'color': '#2d5c9e'}),
    (r'^SM_Prop_(ArcadeMachine|Jukebox)', 'cabinetTelevision', P, [0.8, 1.8, 0.8], {'color': '#5b2a86'}),
]
COMPILED = [(re.compile(p), *rest) for p, *rest in RULES]


def rule_for(name):
    for rx, model, kind, size, opts in COMPILED:
        if rx.search(name):
            return model, kind, size, opts
    return None
