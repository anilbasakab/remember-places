# Places printed on the A0 poster. (name, group, star, position, Hindi)
# position: None = take it from tools/data/landmarks.json by the same name,
# or (lat, lng) taken from OpenStreetMap. Edit this file to add or remove names.

GROUPS = [  # key, heading, colour
    ("chowk", "Circles & chowks", "#c2410c"),
    ("govt", "Government", "#6d28d9"),
    ("transport", "Rail, bus, air, bridges", "#0369a1"),
    ("metro", "Metro stations", "#0891b2"),
    ("ghosp", "Govt & trust hospitals", "#b91c1c"),
    ("phosp", "Private hospitals", "#be185d"),
    ("ground", "Grounds & parks", "#15803d"),
    ("sight", "Sights & worship", "#92400e"),
    ("edu", "Education", "#4338ca"),
    ("loc", "Localities", "#374151"),
]


def g(group, rows):
    return [(r[0], group, r[1], r[2] if len(r) > 2 else None, r[3] if len(r) > 3 else "") for r in rows]


PLACES = (
    g("chowk", [
        ("Income Tax Golambar", 1), ("Dak Bungalow Chowk", 1), ("Kargil Chowk", 1),
        ("Station Golambar", 1), ("Hartali Mor", 1, (25.60698, 85.11723), "हड़ताली मोड़"), ("R Block Chowk", 1, (25.60030, 85.12601), "आर ब्लॉक चौराहा"), ("Zero Mile", 1),
        ("Saguna Mor", 1), ("Boring Road Chowk", 0), ("Kotwali Chowk", 0, (25.61066, 85.13410)),
        ("JP Golambar", 0, (25.61639, 85.14206)), ("Patliputra Golambar", 0, (25.62831, 85.11090)), ("Rajapur Pul", 0),
        ("Sheikhpura Mor", 0, (25.60423, 85.09351)), ("Raja Bazar", 0), ("Ashiana Mor", 0), ("Gola Road Mor", 0),
        ("Dinkar Golambar", 0, (25.61087, 85.15955)), ("Bhikhna Pahari", 0, (25.61506, 85.16576)), ("Chiraiyatand Flyover", 0),
        ("Anisabad Golambar", 0, (25.58528, 85.09588)),
    ]) +
    g("govt", [
        ("Main Secretariat", 1), ("Vikas Bhawan", 1),
        ("Patna High Court", 1), ("Bihar Vidhan Sabha", 1, (25.59890, 85.11880), "बिहार विधान सभा"), ("Raj Bhavan", 1),
        ("Patna Collectorate", 1),
        ("District Guest House\n(Circuit House)", 1, (25.60259, 85.12627), "जिला अतिथि गृह"), ("Samrat Ashok Convention Centre", 0),
        ("Patna Municipal Corporation", 0, (25.6093, 85.13502)),
        ("City Civil Court", 0, (25.6059, 85.20873)),
        ("School Examination Board", 0, (25.60887, 85.13403)),
        ("Technology Bhawan", 0, (25.60649, 85.1149)),
        ("Sardar Patel Bhawan (Police HQ)", 1, (25.60473, 85.0977), "सरदार पटेल भवन"),
        ("Bihar Vidhan Parishad", 0, (25.60014, 85.11813)),
    ]) +
    g("transport", [
        ("Patna Junction", 1), ("Rajendra Nagar Terminal", 1), ("Patliputra Junction", 1),
        ("Danapur Station", 1), ("Patna Sahib Station", 1),
        ("Gulzarbagh Station", 0, (25.59772, 85.20426)),
        ("Phulwari Sharif Station", 0, (25.58661, 85.08028)),
        ("Sachiwalaya Halt", 0, (25.59599, 85.11746)),
        ("Patna Airport (JPNIA)", 1), ("Patliputra ISBT, Bairiya", 1),
        ("MG Setu\n(Gandhi Setu)", 1, (25.6470, 85.2255), "गांधी सेतु"),
        ("JP Setu", 1, (25.6660, 85.1020), "जेपी सेतु"),
        ("Nitish Setu\n(Kacchi Dargah–Bidupur)", 1, (25.6010, 85.3190), "कच्ची दरगाह–बिदुपुर पुल"),
    ]) +
    g("metro", [
        ("ISBT metro", 0, (25.57632, 85.18975)), ("Zero Mile metro", 0, (25.58567, 85.18675)),
        ("Bhootnath metro", 0, (25.58547, 85.17358)), ("Khemnichak metro (no stop yet)", 0, (25.58475, 85.16359)),
        ("Malahi Pakri metro", 0, (25.59351, 85.15712)),
    ]) +
    g("ghosp", [
        ("PMCH", 1), ("NMCH", 1, (25.60257, 85.19836), "एनएमसीएच"), ("IGIMS", 1), ("AIIMS Patna", 1),
        ("LNJP Orthopaedic Hospital", 0, (25.60683, 85.10163)),
        ("Guru Gobind Singh Hospital", 0, (25.59968, 85.21425)),
        ("New Gardiner Road Hospital", 0, (25.61029, 85.13091)),
        ("RMRIMS", 0, (25.59975, 85.19752)),
        ("Danapur Sub-divisional Hospital", 0, (25.63464, 85.04577)),
        ("Mahavir Cancer Sansthan", 0, (25.57804, 85.08092)),
        ("Kurji Holy Family Hospital", 0, (25.64192, 85.10177)),
    ]) +
    g("phosp", [
        ("Paras HMRI Hospital", 1, (25.60558, 85.08256), "पारस अस्पताल"),
        ("Jay Prabha Medanta", 1, (25.59889, 85.1529), "मेदांता"),
        ("Ruban Memorial Hospital", 1, (25.62767, 85.11193), "रुबन अस्पताल"),
        ("Mediversal Hospital", 0, (25.59773, 85.15747)),
        ("Big Apollo Spectra", 0, (25.58781, 85.19593)),
        ("Ford Hospital", 0, (25.58424, 85.16302)), ("Sahyog Hospital", 0, (25.6291, 85.10827)),
        ("Jagdish Memorial Hospital", 0, (25.59899, 85.15728)),
    ]) +
    g("ground", [
        ("Gandhi Maidan", 1), ("Patna Zoo", 1), ("Eco Park", 0), ("Moin-ul-Haq Stadium", 0),
        ("Patliputra Sports Complex", 0, (25.59509, 85.15355)),
        ("Veterinary College Ground", 0, (25.59779, 85.08483)),
        ("Sanjay Gandhi Stadium", 0, (25.59474, 85.11606)),
        ("Buddha Smriti Park", 0, (25.60616, 85.13597)),
    ]) +
    g("sight", [
        ("Bihar Museum", 1), ("Golghar", 1), ("Takht Sri Harmandir Sahib", 1),
        ("Mahavir Mandir", 1, (25.6039, 85.1374), "महावीर मंदिर"),
        ("Patna Museum", 0), ("Indira Gandhi Planetarium", 0), ("Bapu Tower", 0),
        ("Science Centre", 0, (25.61631, 85.14108)), ("Gandhi Museum", 0, (25.62089, 85.14243)),
        ("Kumhrar", 0), ("Agam Kuan", 0), ("Sadaquat Ashram", 0),
        ("Badi Patan Devi", 0, (25.60495, 85.20603)),
        ("Khuda Bakhsh Library", 0, (25.61935, 85.16258)),
        ("Padri Ki Haveli", 0, (25.60123, 85.21942)),
    ]) +
    g("edu", [
        ("Patna University", 0, (25.62165, 85.16438)), ("NIT Patna", 0),
        ("A.N. College", 0, (25.61875, 85.11004)),
        ("Patna Women's College", 0, (25.61132, 85.12498)),
        ("Chanakya National Law University", 0, (25.59393, 85.13334)),
    ]) +
    g("loc", [
        ("Kankarbagh", 1), ("Rajendra Nagar", 1), ("Patliputra Colony", 1), ("Gardanibagh", 1),
        ("Patna City", 1), ("Danapur Cantonment", 1), ("Phulwari Sharif", 1), ("Digha", 1),
        ("Khagaul", 0), ("Kurji", 0), ("Rukanpura", 0), ("Shastri Nagar", 0),
        ("Rajbanshi Nagar", 0), ("Sachivalaya area", 0), ("Kadamkuan", 0), ("Lohanipur", 0),
        ("Bahadurpur", 0), ("Shivpuri", 0), ("Gulzarbagh", 0), ("Didarganj", 0),
        ("Sonepur", 1, (25.6945, 85.1760), "सोनपुर (सारण)"),
        ("Hajipur", 1, (25.6920, 85.2150), "हाजीपुर (वैशाली)"),
        ("To Bidupur", 1, (25.6260, 85.3440), "बिदुपुर (वैशाली)"),
        ("Kacchi Dargah", 0, (25.5640, 85.2620)),
        ("Anisabad", 0, (25.5815, 85.1005), "अनीसाबाद"),
    ])
)

# The main roads to memorise: label, OpenStreetMap names (or road number), colour
KEY_ROADS = [
    ("JP GANGA PATH", ["JP Ganga Path", "Patna Marine Drive", "Marine Drive"], None, "#0e7490"),
    ("ASHOK RAJPATH", ["Ashok Raj Path", "Ashok Rajpath"], None, "#b91c1c"),
    ("BAILEY ROAD", ["Bailey Road", "Bailey Road Flyover"], None, "#d97706"),
    ("NEW BYPASS", [], "NH22", "#7c3aed"),
    ("OLD BYPASS (KANKARBAGH MAIN ROAD)", ["Kankarbagh Main Road", "kankarbagh main road", "Kumhrar Road"], None, "#be185d"),
    ("ATAL PATH", ["Atal Path", "Atal Path Flyover"], None, "#15803d"),
    ("AIIMS–DIGHA ELEVATED ROAD", ["AIIMS- Digha elevated road"], None, "#1d4ed8"),
    ("BORING ROAD", ["Boring Road"], None, "#a16207"),
    ("BORING CANAL ROAD", ["East Boring Canal Road", "West Boring Canal Road"], None, "#4d7c0f"),
    ("FRASER ROAD", ["Fraser Road", "Fraser Road (Mazrul Haque Path)"], None, "#9f1239"),
    ("EXHIBITION ROAD", ["Exhibition Road"], None, "#6b21a8"),
    ("BIRCHAND PATEL PATH", ["Birchand Patel Path (Gardner Road)"], None, "#155e75"),
    ("GOLA ROAD", ["Gola Road"], None, "#854d0e"),
]
