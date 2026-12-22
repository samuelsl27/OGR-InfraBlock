# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""External data the tests contrast with (rule 1): numbers transcribed from the reference program's
examples, which are private and never published (``../Referencias/``; rule 9: not named). Spec 005
transcribed the results of two of its tutorials as its batch calculation writes them, with all their
figures (decision 4 of its re-evaluation).

The section of its quick-start tutorial (spec 002, non-functional requirement; spec 005 uses it for
its table of wedges): 17 vertices in metres, as its example file stores them — a box with a stepped
floor and an arched roof of 12 segments, anticlockwise from (264.5, 303), x from 264.5 to 277.5 and y
from 303 to 320 (its capture 052)."""

from __future__ import annotations

import math
from pathlib import Path

#: an infinitely stable wedge (the reference writes 3.4e38)
INF = math.inf

QUICK_START_SECTION: tuple[tuple[float, float], ...] = (
    (264.5, 303.0),
    (273.0, 303.0),
    (273.0, 306.0),
    (277.5, 306.0),
    (277.5, 317.0),
    (276.636607108267, 317.876177967748),
    (275.65631536735, 318.619254827403),
    (274.579455265819, 319.213819742608),
    (273.428360044962, 319.647541899274),
    (272.226902524728, 319.911426237073),
    (271.0, 320.0),
    (269.773097475272, 319.911426237073),
    (268.571639955038, 319.647541899274),
    (267.420544734181, 319.213819742608),
    (266.34368463265, 318.619254827403),
    (265.363392891733, 317.876177967748),
    (264.5, 317.0),
)


def private_examples(pattern: str) -> list[Path]:
    """The files of the reference program's installed examples that match ``pattern``, when the
    private references are next to the repository; an empty list elsewhere (the continuous
    integration), and the test that needs them is skipped saying why."""

    root = Path(__file__).resolve().parent.parent.parent / "Referencias" / "Ejemplos"
    return sorted(root.glob(f"*/*/tutorials/{pattern}")) if root.is_dir() else []


#: its quick-start tutorial computed in batch (MN, MPa, m, m², m³, degrees; INF when stable; the joint
#: values J1, J2, J3; None where it gives none): every wedge it forms, by its number
QUICK_START_WEDGES: dict[int, dict] = {
    1: {"fs": INF, "volume": 89.02373520032029, "weight": 2.4036408504086477, "z_length": 9.653934785048703, "exposed_area": 66.00071429281834, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 4.9972443650966625, "apex_angle": 79.10660535086872, "mode": 'Stable', "trend_plunge": 'N/A', "code": '000', "area": (38.974061395680394, 28.835702896662177, 42.68495815900147), "persistence": (13.44829867898246, 9.994488730193403, 13.44829867898243), "trace": (16.95364260662468, 9.994488730193403, 18.599522883969584), "normal": (None, None, None), "strength": (None, None, None)},
    3: {"fs": 1.05931639781969, "volume": 36.972222222318806, "weight": 0.9982500000026078, "z_length": 12.268905788154687, "exposed_area": 42.77996026178596, "pressure": 0.0, "resisting": 0.6922717688811333, "driving": 0.653508026785938, "shear": 0.653508026785938, "apex_height": 2.5927248643506573, "apex_angle": 79.10660535086915, "mode": 'Sliding on J1&J3', "trend_plunge": '330.00/40.89', "code": '010', "area": (8.523436238007484, 31.809897095324068, 23.286460857312445), "persistence": (6.407595812371524, 13.445298406454878, 14.200938936093861), "trace": (6.407595812371524, 13.445298406454878, 14.20093893609386), "normal": (0.5704285714300562, 0.0, 0.5704285714300685), "strength": (0.0, 0.0, 0.0)},
    6: {"fs": 0.21013831273059977, "volume": 77.90385397102911, "weight": 2.103404057217786, "z_length": 15.728827651368993, "exposed_area": 70.39212248567486, "pressure": 0.025947291504244675, "resisting": 0.3827882337310145, "driving": 1.8216013479738669, "shear": 1.8216013479738669, "apex_height": 3.3238923864068965, "apex_angle": 79.10660535087017, "mode": 'Sliding on J2', "trend_plunge": '150.00/60.00', "code": '101', "area": (14.06131353106155, 52.28093047749101, 38.344260182253805), "persistence": (9.041238949915023, 17.236971658917692, 18.690939096174844), "trace": (9.360020357929876, 17.236971658917692, 19.312888828823578), "normal": (0.0, 1.0517020286088805, 0.0), "strength": (0.0, 0.0, 0.0)},
    8: {"fs": 0.0, "volume": 39.14782639214835, "weight": 1.0569913125880055, "z_length": 10.09970137802592, "exposed_area": 34.9111089797278, "pressure": 0.031820274082909744, "resisting": 0.0, "driving": 1.0569913125880055, "shear": 0.0, "apex_height": 3.847338787057514, "apex_angle": 79.10660535086876, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111', "area": (21.042205983578803, 26.260817957017412, 19.132061428804498), "persistence": (12.740519391906961, 11.312925607713836, 10.217838743874992), "trace": (14.42155987546261, 11.473411919517437, 10.655051744747034), "normal": (0.0, 0.0, 0.0), "strength": (0.0, 0.0, 0.0)},
    9: {"fs": 0.751533727998471, "volume": 43.980028526576234, "weight": 1.1874607702175584, "z_length": 0.0, "exposed_area": 48.027908897238376, "pressure": 0.004978158248747224, "resisting": 0.7728556364459179, "driving": 1.0283711930058452, "shear": 1.0283711930058452, "apex_height": 2.7471544901527762, "apex_angle": 79.10660535086915, "mode": 'Sliding on J1', "trend_plunge": '30.00/60.00', "code": '011', "area": (35.712114512860126, 9.569032243729813, 26.143082269144138), "persistence": (14.24613633193426, 6.78924935270719, 15.046784832082675), "trace": (14.24613633193426, 6.78924935270719, 15.046784832082675), "normal": (0.5937303851087727, 0.0, 0.0), "strength": (0.0, 0.0, 0.0)},
    10: {"fs": 0.6353985330421232, "volume": 43.98018008133401, "weight": 1.1874648621960182, "z_length": 0.0, "exposed_area": 48.02801923298102, "pressure": 0.005473731904996108, "resisting": 0.49394498751583316, "driving": 0.7773782308733903, "shear": 0.7773782308733903, "apex_height": 2.747157645705191, "apex_angle": 79.10660535086963, "mode": 'Sliding on J2&J3', "trend_plunge": '210.00/40.89', "code": '100', "area": (35.71219655522528, 9.569054226912908, 26.143142328309487), "persistence": (14.246152695932267, 6.789257151261128, 15.046802115755321), "trace": (14.246152695932267, 6.789257151261128, 15.046802115755321), "normal": (0.0, 0.678551349826272, 0.678551349826275), "strength": (0.0, 0.0, 0.0)},
}

#: the shear strength of each joint of those wedges (J1, J2, J3, MN) as its information viewer gives it, three
#: decimals (capture 075): its batch results write 0 for every joint («strength» above), a fault of that output
QUICK_START_SHEAR_STRENGTH: dict[int, tuple[float, float, float]] = {
    1: (0.0, 0.0, 0.0), 3: (0.485, 0.0, 0.208), 6: (0.0, 0.383, 0.0), 8: (0.0, 0.0, 0.0), 9: (0.773, 0.0, 0.0),
    10: (0.0, 0.247, 0.247),
}

#: its tutorial of joint combinations computed in batch: for each combination of three of its five joints
#: (in lexicographic order) and each wedge number, the wedge it forms, as above without the joint values
COMBINATIONS_WEDGES: dict[tuple[int, int, int], dict[int, dict]] = {
    (1, 2, 3): {
        1: {"fs": INF, "volume": 70.04863310595296, "weight": 1.8913130938607299, "z_length": 10.702513182777764, "exposed_area": 61.48712291761987, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 3.4322371168955432, "apex_angle": 108.43494882292194, "mode": 'Stable', "trend_plunge": 'N/A', "code": '000'},
        2: {"fs": 34.515254635494536, "volume": 0.1829644401592534, "weight": 0.004940039884299842, "z_length": 3.222398549481378, "exposed_area": 1.3713018063216786, "pressure": 0.0, "resisting": 0.07625292979990533, "driving": 0.0022092529985709253, "shear": 0.0022092529985709253, "apex_height": 0.44883420112301387, "apex_angle": 71.56505117707793, "mode": 'Sliding on J1&J2', "trend_plunge": '120.00/26.57', "code": '001'},
        4: {"fs": 7.678061806175216, "volume": 4.17550360870291, "weight": 0.11273859743497858, "z_length": 12.266761522665425, "exposed_area": 11.5394733497065, "pressure": 0.0, "resisting": 0.6120814720477884, "driving": 0.07971822674773354, "shear": 0.07971822674773354, "apex_height": 1.215505503009731, "apex_angle": 71.56505117707793, "mode": 'Sliding on J1', "trend_plunge": '180.00/45.00', "code": '011'},
        5: {"fs": 34.49072066028766, "volume": 0.1846002425324292, "weight": 0.004984206548375589, "z_length": 3.3361028441149636, "exposed_area": 1.381633724267615, "pressure": 0.0, "resisting": 0.07687998643288817, "driving": 0.0022290049312134893, "shear": 0.0022290049312134893, "apex_height": 0.45058406117940636, "apex_angle": 71.56505117707795, "mode": 'Sliding on J2&J3', "trend_plunge": '360.00/26.57', "code": '100'},
        7: {"fs": 5.92683272841714, "volume": 6.851496870826995, "weight": 0.18499041551232887, "z_length": 9.451096070775003, "exposed_area": 14.75267283395185, "pressure": 0.0, "resisting": 0.7752770007820842, "driving": 0.13080797726328525, "shear": 0.13080797726328525, "apex_height": 1.509072011229751, "apex_angle": 71.56505117707796, "mode": 'Sliding on J3', "trend_plunge": '300.00/45.00', "code": '110'},
        8: {"fs": 4.722927452336723, "volume": 3.6350453901593096, "weight": 0.09814622553430136, "z_length": 4.96527358448887, "exposed_area": 10.01064605676961, "pressure": 0.0, "resisting": 0.46353750291918333, "driving": 0.09814622553430136, "shear": 0.0, "apex_height": 1.211942399179887, "apex_angle": 108.43494882292198, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": 0.7002075382097089, "volume": 85.57541004699993, "weight": 2.310536071268998, "z_length": 0.0, "exposed_area": 55.5303986358206, "pressure": 0.007336699524466535, "resisting": 1.1439960819589279, "driving": 1.6337957241704335, "shear": 1.6337957241704335, "apex_height": 4.623165625456094, "apex_angle": 71.56505117707799, "mode": 'Sliding on J2', "trend_plunge": '60.00/45.00', "code": '101'},
        10: {"fs": 1.7714005244496496, "volume": 60.75185525856145, "weight": 1.640300091981159, "z_length": 0.0, "exposed_area": 44.191406948483106, "pressure": 0.0, "resisting": 1.2994365432660495, "driving": 0.7335645018338058, "shear": 0.7335645018338058, "apex_height": 4.1242308937606795, "apex_angle": 71.56505117707799, "mode": 'Sliding on J1&J3', "trend_plunge": '240.00/26.57', "code": '010'},
    },
    (1, 2, 4): {
        1: {"fs": INF, "volume": 0.0038079474782311273, "weight": 0.00010281458191224043, "z_length": 1.1615888315700833, "exposed_area": 0.13512612146181557, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 0.09131609649518631, "apex_angle": 36.463729648832995, "mode": 'Stable', "trend_plunge": 'N/A', "code": '000'},
        2: {"fs": 37.1703227076525, "volume": 0.10411993865635476, "weight": 0.0028112383437215783, "z_length": 2.39004322009857, "exposed_area": 0.8569892253644565, "pressure": 0.0, "resisting": 0.046731422074697354, "driving": 0.001257224007503073, "shear": 0.001257224007503073, "apex_height": 0.4155315203916698, "apex_angle": 37.76124390703502, "mode": 'Sliding on J1&J2', "trend_plunge": '120.00/26.57', "code": '001'},
        3: {"fs": INF, "volume": 1.1144085709723432, "weight": 0.030089031416253267, "z_length": 22.933243353812667, "exposed_area": 3.002955069515643, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 1.2558655918313455, "apex_angle": 36.46372964883299, "mode": 'Stable', "trend_plunge": 'N/A', "code": '010'},
        6: {"fs": 4.158513076103367, "volume": 15.834558419105853, "weight": 0.42753307731585805, "z_length": 9.78376785110758, "exposed_area": 18.33673636448402, "pressure": 0.0, "resisting": 1.2566910534318163, "driving": 0.30219721098228886, "shear": 0.30219721098228886, "apex_height": 3.011676063885506, "apex_angle": 36.46372964883299, "mode": 'Sliding on J2&J3', "trend_plunge": '62.23/44.98', "code": '101'},
        7: {"fs": 5.225673969589963, "volume": 4.0918400241782535, "weight": 0.11047968065281284, "z_length": 6.985618381640084, "exposed_area": 9.576692228787186, "pressure": 0.0, "resisting": 0.5232393919019888, "driving": 0.1001285948849666, "shear": 0.1001285948849666, "apex_height": 1.41308304199702, "apex_angle": 37.761243907035066, "mode": 'Sliding on J3', "trend_plunge": '360.00/65.00', "code": '110'},
        8: {"fs": 16.095684361845986, "volume": 0.19241636066842135, "weight": 0.0051952417380473764, "z_length": 5.919742874451654, "exposed_area": 1.851305533643982, "pressure": 0.0, "resisting": 0.08362097119909873, "driving": 0.0051952417380473764, "shear": 0.0, "apex_height": 0.34850157547718374, "apex_angle": 36.463729648833, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": 0.7401970386723241, "volume": 223.69168549607025, "weight": 6.039675508393897, "z_length": 0.0, "exposed_area": 72.51072089860673, "pressure": 0.013030221048842772, "resisting": 3.159960692707612, "driving": 4.269080430766877, "shear": 4.269080430766877, "apex_height": 9.254839121329232, "apex_angle": 36.46372964883299, "mode": 'Sliding on J2&J3', "trend_plunge": '62.23/44.98', "code": '101'},
        10: {"fs": INF, "volume": 124.39619216987882, "weight": 3.358697188586728, "z_length": 0.0, "exposed_area": 49.035098573050995, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 7.610641915069702, "apex_angle": 36.46372964883295, "mode": 'Stable', "trend_plunge": 'N/A', "code": '010'},
    },
    (1, 2, 5): {
        2: {"fs": INF, "volume": 14042.988964014772, "weight": 379.1607020283988, "z_length": 37.00702968618033, "exposed_area": 278.3973161875918, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 223.3017991188191, "apex_angle": 2.5606459690392267, "mode": 'Stable', "trend_plunge": 'N/A', "code": '001'},
        7: {"fs": 1.6373522506574931, "volume": 14543.832799781914, "weight": 392.6834855941117, "z_length": 35.417624011292176, "exposed_area": 214.00321598119902, "pressure": 0.0, "resisting": 317.4963869904002, "driving": 193.90841943931537, "shear": 193.90841943931537, "apex_height": 227.06299257120847, "apex_angle": 2.560645969038942, "mode": 'Sliding on J1&J3', "trend_plunge": '124.60/29.59', "code": '110'},
        9: {"fs": 1.6373522506574858, "volume": 150.58712230599212, "weight": 4.065852302261788, "z_length": 0.0, "exposed_area": 18.981157806421116, "pressure": 0.0, "resisting": 3.287363648745382, "driving": 2.0077314746569206, "shear": 2.0077314746569206, "apex_height": 23.800516887602633, "apex_angle": 2.560645969039084, "mode": 'Sliding on J1&J3', "trend_plunge": '124.60/29.59', "code": '110'},
        10: {"fs": INF, "volume": 150.57493470942416, "weight": 4.065523237154452, "z_length": 0.0, "exposed_area": 18.980133647069486, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 23.799874781072386, "apex_angle": 2.5606459690392267, "mode": 'Stable', "trend_plunge": 'N/A', "code": '001'},
    },
    (1, 3, 4): {
        1: {"fs": INF, "volume": 0.06442873901006961, "weight": 0.0017395759532718796, "z_length": 21.400835365827287, "exposed_area": 0.7825841283543571, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 0.28476097259918, "apex_angle": 36.46372964883299, "mode": 'Stable', "trend_plunge": 'N/A', "code": '000'},
        3: {"fs": INF, "volume": 1.4100175871239076, "weight": 0.03807047485234551, "z_length": 4.900752655894615, "exposed_area": 4.001081320257693, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 1.1770696767712219, "apex_angle": 36.46372964883302, "mode": 'Stable', "trend_plunge": 'N/A', "code": '010'},
        4: {"fs": 12.953727379576362, "volume": 1.3143601866451995, "weight": 0.03548772503942039, "z_length": 9.864660811414282, "exposed_area": 6.202366869591957, "pressure": 0.0, "resisting": 0.3250557961773677, "driving": 0.025093611024257813, "shear": 0.025093611024257813, "apex_height": 0.6969029808036037, "apex_angle": 47.128092056766675, "mode": 'Sliding on J1', "trend_plunge": '180.00/45.00', "code": '011'},
        5: {"fs": 39.604305778932186, "volume": 0.027686347404734274, "weight": 0.0007475313799278254, "z_length": 2.366091553515966, "exposed_area": 0.4920130689277507, "pressure": 0.0, "resisting": 0.020934222480747378, "driving": 0.0005285845078967019, "shear": 0.0005285845078967019, "apex_height": 0.1903857851882792, "apex_angle": 47.128092056766675, "mode": 'Sliding on J2', "trend_plunge": '300.00/45.00', "code": '100'},
        6: {"fs": 2.017724979067428, "volume": 57.5352522994272, "weight": 1.5534518120845344, "z_length": 15.333565811586896, "exposed_area": 46.86114115564623, "pressure": 0.0, "resisting": 2.2155445520226835, "driving": 1.0980409000272604, "shear": 1.0980409000272604, "apex_height": 4.058922689092594, "apex_angle": 36.463729648832974, "mode": 'Sliding on J2&J3', "trend_plunge": '297.77/44.98', "code": '101'},
        8: {"fs": 8.998909255158997, "volume": 0.5279387205194952, "weight": 0.01425434545402637, "z_length": 5.774596067167363, "exposed_area": 3.0559087040665722, "pressure": 0.0, "resisting": 0.1282735612324715, "driving": 0.01425434545402637, "shear": 0.0, "apex_height": 0.5767860300130684, "apex_angle": 36.46372964883303, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": INF, "volume": 50.42535345948376, "weight": 1.3614845434060614, "z_length": 0.0, "exposed_area": 26.28015809327687, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 5.756284259840564, "apex_angle": 36.463729648832974, "mode": 'Stable', "trend_plunge": 'N/A', "code": '010'},
        10: {"fs": 0.7401970386723229, "volume": 53.30568181027854, "weight": 1.4392534088775206, "z_length": 0.0, "exposed_area": 27.271624455648876, "pressure": 0.005208123783681455, "resisting": 0.7530179713426066, "driving": 1.0173209726605774, "shear": 1.0173209726605774, "apex_height": 5.863862113931075, "apex_angle": 36.46372964883299, "mode": 'Sliding on J2&J3', "trend_plunge": '297.77/44.98', "code": '101'},
    },
    (1, 3, 5): {
        1: {"fs": 1184.2403114541432, "volume": 0.0019454488289330912, "weight": 5.2527118381193466e-05, "z_length": 0.8929644614869573, "exposed_area": 0.14828933837581174, "pressure": 0.0, "resisting": 0.005913180129337553, "driving": 4.993226520111181e-06, "shear": 4.993226520111181e-06, "apex_height": 0.04112216046653553, "apex_angle": 105.83090132879781, "mode": 'Sliding on J2&J3', "trend_plunge": '215.48/5.45', "code": '000'},
        3: {"fs": 31.16403426184441, "volume": 0.23654665650402348, "weight": 0.006386759725608634, "z_length": 4.118784820565595, "exposed_area": 1.9831960021594959, "pressure": 0.0, "resisting": 0.09951859945551773, "driving": 0.003193379862804317, "shear": 0.003193379862804317, "apex_height": 0.41212205607060565, "apex_angle": 30.39690917346484, "mode": 'Sliding on J3', "trend_plunge": '135.00/30.00', "code": '010'},
        4: {"fs": 2.354160584368825, "volume": 61.59477520395942, "weight": 1.6630589305069043, "z_length": 22.200434205100766, "exposed_area": 55.723842815784394, "pressure": 0.0, "resisting": 2.7683992629177245, "driving": 1.175960247274279, "shear": 1.175960247274279, "apex_height": 3.9662249497154023, "apex_angle": 30.2017093081958, "mode": 'Sliding on J1', "trend_plunge": '180.00/45.00', "code": '011'},
        5: {"fs": INF, "volume": 125.11167080050332, "weight": 3.3780151116135895, "z_length": 32.82939269526736, "exposed_area": 118.70616935142678, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 3.7561251661529043, "apex_angle": 30.201709308195788, "mode": 'Stable', "trend_plunge": 'N/A', "code": '100'},
        6: {"fs": 6.483904815232621, "volume": 8.90806416843523, "weight": 0.2405177325477512, "z_length": 12.486082807717324, "exposed_area": 21.56439416626035, "pressure": 0.0, "resisting": 1.1027288421688728, "driving": 0.17007171968012774, "shear": 0.17007171968012774, "apex_height": 1.3862150541628335, "apex_angle": 30.396909173464916, "mode": 'Sliding on J2', "trend_plunge": '300.00/45.00', "code": '101'},
        8: {"fs": 38.292885977807295, "volume": 0.061035893982018946, "weight": 0.0016479691375145115, "z_length": 3.4982006846579603, "exposed_area": 1.4585649146199642, "pressure": 0.0, "resisting": 0.06310549427778862, "driving": 0.0016479691375145115, "shear": 0.0, "apex_height": 0.14030141340713492, "apex_angle": 105.83090132879796, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": 1.637352250657488, "volume": 43.369129456996234, "weight": 1.1709664953388983, "z_length": 0.0, "exposed_area": 24.1497497259805, "pressure": 0.0, "resisting": 0.9467615654741081, "driving": 0.578227174448217, "shear": 0.578227174448217, "apex_height": 5.3875253303771515, "apex_angle": 30.201709308195813, "mode": 'Sliding on J1&J3', "trend_plunge": '124.60/29.59', "code": '110'},
        10: {"fs": 1.7714005244496493, "volume": 41.39310150393317, "weight": 1.1176137406061954, "z_length": 0.0, "exposed_area": 23.410506508512036, "pressure": 0.0, "resisting": 0.8853673439997806, "driving": 0.49981205931665423, "shear": 0.49981205931665423, "apex_height": 5.304426218486476, "apex_angle": 30.201709308195774, "mode": 'Sliding on J1&J2', "trend_plunge": '240.00/26.57', "code": '001'},
    },
    (1, 4, 5): {
        1: {"fs": INF, "volume": 0.008765300079781435, "weight": 0.00023666310215409873, "z_length": 1.371786275459184, "exposed_area": 0.27453118166776763, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 0.10950652872163275, "apex_angle": 41.01283904802027, "mode": 'Stable', "trend_plunge": 'N/A', "code": '000'},
        2: {"fs": INF, "volume": 72.37322029746159, "weight": 1.9540769480314628, "z_length": 30.79645156735936, "exposed_area": 45.59989755504063, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 6.401975535680461, "apex_angle": 19.425264348292824, "mode": 'Stable', "trend_plunge": 'N/A', "code": '001'},
        3: {"fs": 567.4406958978744, "volume": 0.00017626011199124107, "weight": 4.759023023763509e-06, "z_length": 1.0497505504410154, "exposed_area": 0.036823209466963935, "pressure": 0.0, "resisting": 0.0013502316681992007, "driving": 2.3795115118817805e-06, "shear": 2.3795115118817805e-06, "apex_height": 0.016026959251282356, "apex_angle": 20.704811054635485, "mode": 'Sliding on J3', "trend_plunge": '135.00/30.00', "code": '010'},
        6: {"fs": 142.69550760177682, "volume": 0.003721339113691824, "weight": 0.00010047615606967924, "z_length": 1.7525754763207502, "exposed_area": 0.2651242029548383, "pressure": 0.0, "resisting": 0.012994184355003095, "driving": 9.10623226574604e-05, "shear": 9.10623226574604e-05, "apex_height": 0.046672527517260746, "apex_angle": 20.70481105463543, "mode": 'Sliding on J2', "trend_plunge": '0.00/65.00', "code": '101'},
        7: {"fs": 1.956386942899202, "volume": 360.3618991537395, "weight": 9.729771277150967, "z_length": 23.621022066150804, "exposed_area": 99.66706599956332, "pressure": 0.0, "resisting": 9.399644225567366, "driving": 4.80459362074758, "shear": 4.80459362074758, "apex_height": 11.64602058543166, "apex_angle": 19.425264348292842, "mode": 'Sliding on J1&J3', "trend_plunge": '124.60/29.59', "code": '110'},
        8: {"fs": 14.146776755767645, "volume": 0.41330553988534235, "weight": 0.011159249576904243, "z_length": 6.719458372190986, "exposed_area": 3.557978947065667, "pressure": 0.0, "resisting": 0.15786741252635886, "driving": 0.011159249576904243, "shear": 0.0, "apex_height": 0.40025739226075047, "apex_angle": 41.012839048019835, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": 1.6373522506574856, "volume": 57.26119634420533, "weight": 1.5460523012935439, "z_length": 0.0, "exposed_area": 22.888788432708694, "pressure": 0.0, "resisting": 1.250029700169934, "driving": 0.7634458007847605, "shear": 0.7634458007847605, "apex_height": 7.505141197737347, "apex_angle": 19.425264348292824, "mode": 'Sliding on J1&J3', "trend_plunge": '124.60/29.59', "code": '110'},
        10: {"fs": INF, "volume": 57.15256388871691, "weight": 1.5431192249953567, "z_length": 0.0, "exposed_area": 22.85983046107318, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 7.500392094250979, "apex_angle": 19.425264348292824, "mode": 'Stable', "trend_plunge": 'N/A', "code": '001'},
    },
    (2, 3, 4): {
        1: {"fs": 277.2454677956381, "volume": 0.0009105564810992922, "weight": 2.458502498968089e-05, "z_length": 0.2622670582673752, "exposed_area": 0.06549741953788685, "pressure": 0.0, "resisting": 0.0030482466645100834, "driving": 1.0994757421091524e-05, "shear": 1.0994757421091524e-05, "apex_height": 0.04199121864580657, "apex_angle": 50.04563494572621, "mode": 'Sliding on J1&J2', "trend_plunge": '0.00/26.57', "code": '000'},
        2: {"fs": INF, "volume": 218.03416170529997, "weight": 5.886922366043099, "z_length": 14.681856561696751, "exposed_area": 84.19476216134491, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 8.079027114354018, "apex_angle": 38.43494882292198, "mode": 'Stable', "trend_plunge": 'N/A', "code": '001'},
        4: {"fs": 15.546024631566771, "volume": 1.1130383257019227, "weight": 0.030052034793951913, "z_length": 4.67246465500666, "exposed_area": 4.5993560484856175, "pressure": 0.0, "resisting": 0.3302280541838955, "driving": 0.021241961338035922, "shear": 0.021241961338035922, "apex_height": 0.7981337375675914, "apex_angle": 50.045634945725986, "mode": 'Sliding on J1&J3', "trend_plunge": '62.23/44.98', "code": '011'},
        5: {"fs": 36.06318109165823, "volume": 0.023181089813964707, "weight": 0.0006258894249770471, "z_length": 1.4762053862350195, "exposed_area": 0.37862540921757826, "pressure": 0.0, "resisting": 0.015960505737496456, "driving": 0.00044257065667421884, "shear": 0.00044257065667421884, "apex_height": 0.2084454537481305, "apex_angle": 50.04563494572577, "mode": 'Sliding on J2', "trend_plunge": '300.00/45.00', "code": '100'},
        7: {"fs": 1.0032093127938755, "volume": 174.58732906870233, "weight": 4.713857884854963, "z_length": 17.931814126518095, "exposed_area": 66.86008781096652, "pressure": 0.0, "resisting": 4.285916953748732, "driving": 4.272206108028164, "shear": 4.272206108028164, "apex_height": 8.671531721164884, "apex_angle": 38.43494882292198, "mode": 'Sliding on J3', "trend_plunge": '0.00/65.00', "code": '110'},
        8: {"fs": 57.93172590757868, "volume": 0.004241081613397535, "weight": 0.00011450920356173344, "z_length": 0.5639012063259903, "exposed_area": 0.18298921268508764, "pressure": 0.0, "resisting": 0.006633715794633474, "driving": 0.00011450920356173344, "shear": 0.0, "apex_height": 0.07798186406023881, "apex_angle": 50.04563494572594, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": 0.7002075382097097, "volume": 26.61546906577766, "weight": 0.7186176647759968, "z_length": 0.0, "exposed_area": 25.31503619741627, "pressure": 0.005005392136340377, "resisting": 0.3558030550367914, "driving": 0.5081394238435485, "shear": 0.5081394238435485, "apex_height": 3.154109935876068, "apex_angle": 38.43494882292202, "mode": 'Sliding on J1', "trend_plunge": '60.00/45.00', "code": '010'},
        10: {"fs": 0.740197038672324, "volume": 26.621391456099364, "weight": 0.7187775693146828, "z_length": 0.0, "exposed_area": 25.31879140622332, "pressure": 0.002801602935326962, "resisting": 0.37606471782758377, "driving": 0.5080602841942238, "shear": 0.5080602841942238, "apex_height": 3.1543438660609833, "apex_angle": 50.04563494572585, "mode": 'Sliding on J2&J3', "trend_plunge": '297.77/44.98', "code": '101'},
    },
    (2, 3, 5): {
        1: {"fs": INF, "volume": 38.71333661671504, "weight": 1.0452600886513062, "z_length": 21.057305394962096, "exposed_area": 61.51125324481065, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 1.8924116374076865, "apex_angle": 106.46665861686967, "mode": 'Stable', "trend_plunge": 'N/A', "code": '000'},
        2: {"fs": 4.40723825503923, "volume": 65.34170253171582, "weight": 1.7642259683563273, "z_length": 17.101780240359794, "exposed_area": 50.143249069714116, "pressure": 0.0, "resisting": 3.477248570487329, "driving": 0.7889858385830282, "shear": 0.7889858385830282, "apex_height": 4.550298294523596, "apex_angle": 44.71059262138645, "mode": 'Sliding on J1&J2', "trend_plunge": '0.00/26.57', "code": '001'},
        4: {"fs": 34.21078956680245, "volume": 0.06509874937232088, "weight": 0.0017576662330526637, "z_length": 3.3016079660411983, "exposed_area": 1.3901002358124075, "pressure": 0.0, "resisting": 0.04251914366224694, "driving": 0.0012428577124541662, "shear": 0.0012428577124541662, "apex_height": 0.1555630906922466, "apex_angle": 44.71059262138668, "mode": 'Sliding on J1', "trend_plunge": '60.00/45.00', "code": '011'},
        5: {"fs": 1071.9721430054412, "volume": 0.0019272365264749042, "weight": 5.203538621482241e-05, "z_length": 0.8276397895655991, "exposed_area": 0.13287731924346202, "pressure": 0.0, "resisting": 0.005302491416967671, "driving": 4.94648247304385e-06, "shear": 4.94648247304385e-06, "apex_height": 0.043705905903714155, "apex_angle": 44.710592621386866, "mode": 'Sliding on J2&J3', "trend_plunge": '215.48/5.45', "code": '100'},
        7: {"fs": 3.274967880840026, "volume": 115.71684988978775, "weight": 3.124354947024269, "z_length": 17.743308549997078, "exposed_area": 61.29760911221609, "pressure": 0.0, "resisting": 5.116081049924061, "driving": 1.5621774735121345, "shear": 1.5621774735121345, "apex_height": 6.051399818235005, "apex_angle": 44.71059262138645, "mode": 'Sliding on J3', "trend_plunge": '135.00/30.00', "code": '110'},
        8: {"fs": 12.377032774379282, "volume": 0.5955599391165074, "weight": 0.0160801183561457, "z_length": 8.066144921201033, "exposed_area": 4.277456968608696, "pressure": 0.0, "resisting": 0.19902415190991324, "driving": 0.0160801183561457, "shear": 0.0, "apex_height": 0.48481496552017544, "apex_angle": 106.46665861686961, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": 0.7002075382097093, "volume": 71.29478272288966, "weight": 1.924959133518021, "z_length": 0.0, "exposed_area": 43.501920197483905, "pressure": 0.007802465510937329, "resisting": 0.9530886507503004, "driving": 1.3611516568175737, "shear": 1.3611516568175737, "apex_height": 4.916664533374775, "apex_angle": 45.043213469880314, "mode": 'Sliding on J1', "trend_plunge": '60.00/45.00', "code": '011'},
        10: {"fs": 9.117893520341466, "volume": 59.30586284556982, "weight": 1.601258296830385, "z_length": 0.0, "exposed_area": 38.47704223827063, "pressure": 0.0, "resisting": 1.3878853816916341, "driving": 0.1522155724450331, "shear": 0.1522155724450331, "apex_height": 4.623993378569686, "apex_angle": 44.710592621386475, "mode": 'Sliding on J2&J3', "trend_plunge": '215.48/5.45', "code": '100'},
    },
    (2, 4, 5): {
        2: {"fs": 120.61603793330018, "volume": 0.0017709781649428817, "weight": 4.781641045345781e-05, "z_length": 1.7525754763207435, "exposed_area": 0.15621895748507764, "pressure": 0.0, "resisting": 0.005767425977088518, "driving": 4.781641045345781e-05, "shear": 0.0, "apex_height": 0.03846084916470637, "apex_angle": 23.50358573284765, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '001'},
        3: {"fs": 68.83985611498566, "volume": 0.03390390457459891, "weight": 0.0009154054235141706, "z_length": 3.0086151349479935, "exposed_area": 0.5107726132669652, "pressure": 0.0, "resisting": 0.030296894288817974, "driving": 0.00044010687991869114, "shear": 0.00044010687991869114, "apex_height": 0.23240167832862976, "apex_angle": 34.11549067538777, "mode": 'Sliding on J1&J3', "trend_plunge": '116.75/28.74', "code": '010'},
        4: {"fs": 1.3588828079381874, "volume": 143.22483446733472, "weight": 3.8670705306180375, "z_length": 11.224029054514782, "exposed_area": 66.0251709204377, "pressure": 0.0, "resisting": 3.7143671380228778, "driving": 2.733397697229411, "shear": 2.733397697229411, "apex_height": 8.169214000056717, "apex_angle": 23.503585732847682, "mode": 'Sliding on J1&J2', "trend_plunge": '62.23/44.98', "code": '011'},
        5: {"fs": INF, "volume": 377.6059353065556, "weight": 10.195360253277, "z_length": 16.734191420281256, "exposed_area": 119.71618050263498, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 9.939746473450784, "apex_angle": 23.503585732847714, "mode": 'Stable', "trend_plunge": 'N/A', "code": '100'},
        6: {"fs": 9.56000934831566, "volume": 1.3140462886596518, "weight": 0.0354792497938106, "z_length": 10.76308933794423, "exposed_area": 5.780157170244899, "pressure": 0.0, "resisting": 0.307403251298511, "driving": 0.032155120366348926, "shear": 0.032155120366348926, "apex_height": 0.7825904415331588, "apex_angle": 34.11549067538776, "mode": 'Sliding on J2', "trend_plunge": '360.00/65.00', "code": '101'},
        9: {"fs": 0.7401970386723234, "volume": 197.50808822763221, "weight": 5.332718382146069, "z_length": 0.0, "exposed_area": 54.99375710527893, "pressure": 0.01516965341295766, "resisting": 2.790080435520294, "driving": 3.769375301101995, "shear": 3.769375301101995, "apex_height": 10.774391419531135, "apex_angle": 23.5035857328477, "mode": 'Sliding on J1&J2', "trend_plunge": '62.23/44.98', "code": '011'},
        10: {"fs": INF, "volume": 141.34223882816917, "weight": 3.8162404483605674, "z_length": 0.0, "exposed_area": 43.99852441563563, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 9.637294025565598, "apex_angle": 23.503585732847732, "mode": 'Stable', "trend_plunge": 'N/A', "code": '100'},
    },
    (3, 4, 5): {
        1: {"fs": INF, "volume": 71.26106276321934, "weight": 1.9240486946069222, "z_length": 29.225078181050947, "exposed_area": 92.73975218894138, "pressure": 0.0, "resisting": 0.0, "driving": 0.0, "shear": 0.0, "apex_height": 2.3197214087635767, "apex_angle": 71.79767626959007, "mode": 'Stable', "trend_plunge": 'N/A', "code": '000'},
        2: {"fs": 5.132384407392305, "volume": 15.72241981070041, "weight": 0.42450533488891107, "z_length": 18.01094578552411, "exposed_area": 27.495029652466332, "pressure": 0.0, "resisting": 1.540590911872409, "driving": 0.3001706009498151, "shear": 0.3001706009498151, "apex_height": 1.9280646755176143, "apex_angle": 48.302496201427836, "mode": 'Sliding on J1', "trend_plunge": '300.00/45.00', "code": '001'},
        3: {"fs": 490.93733837812346, "volume": 0.01420394252329497, "weight": 0.0003835064481289642, "z_length": 1.8810293859577591, "exposed_area": 0.4457111647164664, "pressure": 0.0, "resisting": 0.01789766712273151, "driving": 3.645611307923497e-05, "shear": 3.645611307923497e-05, "apex_height": 0.1078680219142899, "apex_angle": 50.792157740090964, "mode": 'Sliding on J1&J3', "trend_plunge": '215.48/5.45', "code": '010'},
        6: {"fs": 17.588445266972933, "volume": 0.5388664281828522, "weight": 0.014549393560937011, "z_length": 5.500028580866282, "exposed_area": 5.021151455503566, "pressure": 0.0, "resisting": 0.23192526143246886, "driving": 0.013186228680938123, "shear": 0.013186228680938123, "apex_height": 0.3566123992425983, "apex_angle": 50.792157740091106, "mode": 'Sliding on J2', "trend_plunge": '360.00/65.00', "code": '101'},
        7: {"fs": 6.121664931725622, "volume": 28.70509374517395, "weight": 0.7750375311196966, "z_length": 14.164390462919348, "exposed_area": 35.515782225351956, "pressure": 0.0, "resisting": 2.372260037513328, "driving": 0.3875187655598486, "shear": 0.3875187655598486, "apex_height": 2.59299767158095, "apex_angle": 48.302496201427836, "mode": 'Sliding on J3', "trend_plunge": '135.00/30.00', "code": '110'},
        8: {"fs": 5.603145274714077, "volume": 3.7901604084832625, "weight": 0.10233433102904808, "z_length": 11.870581010374583, "exposed_area": 12.742982978635062, "pressure": 0.0, "resisting": 0.5733941233464369, "driving": 0.10233433102904808, "shear": 0.0, "apex_height": 1.0248100507866418, "apex_angle": 71.79767626959021, "mode": 'Falling', "trend_plunge": '0.00/90.00', "code": '111'},
        9: {"fs": 2.690446799181282, "volume": 43.045595035046674, "weight": 1.1622310659462602, "z_length": 0.0, "exposed_area": 27.29041390444546, "pressure": 0.0, "resisting": 1.0029955540167088, "driving": 0.372798880216448, "shear": 0.372798880216448, "apex_height": 4.731946739880861, "apex_angle": 48.30249620142785, "mode": 'Sliding on J2&J3', "trend_plunge": '80.91/18.71', "code": '100'},
        10: {"fs": 0.7401970386723232, "volume": 48.184127916043636, "weight": 1.3009714537331782, "z_length": 0.0, "exposed_area": 29.421195386159496, "pressure": 0.004363776426552411, "resisting": 0.6806687959341617, "driving": 0.9195778426175062, "shear": 0.9195778426175062, "apex_height": 4.913205661797554, "apex_angle": 48.30249620142788, "mode": 'Sliding on J1&J2', "trend_plunge": '297.77/44.98', "code": '011'},
    },
}

#: the section of its tutorial of joint combinations: 85 vertices in metres, as its example file stores them
#: (from a DXF of a horseshoe with a curved floor)
COMBINATIONS_SECTION: tuple[tuple[float, float], ...] = (
    (11.691288, 4.646752),
    (12.047736, 4.834144),
    (12.374544, 5.069424),
    (12.665344, 5.348),
    (12.914432, 5.6644208),
    (13.116952, 6.0124936),
    (13.268928, 6.3854144),
    (13.367392, 6.7758896),
    (13.4104, 7.1762832),
    (13.397184, 7.578768),
    (13.327928, 7.975464),
    (13.204, 8.358624),
    (13.058624, 8.764512),
    (12.89264, 9.162424),
    (12.724928, 9.544616),
    (12.559864, 9.913048),
    (12.380568, 10.274768),
    (12.187328, 10.629232),
    (11.980424, 10.975904),
    (11.760176, 11.314256),
    (11.52692, 11.643776),
    (11.281008, 11.96396),
    (11.022808, 12.27432),
    (10.75272, 12.574392),
    (10.471152, 12.863712),
    (10.178528, 13.141848),
    (9.875344, 13.405832),
    (9.56188, 13.654824),
    (9.238528, 13.89084),
    (8.905832, 14.113488),
    (8.564336, 14.3224),
    (8.214616, 14.5172),
    (7.85724, 14.6976),
    (7.492824, 14.86328),
    (7.121952, 15.014),
    (6.74524, 15.14952),
    (6.363328, 15.26952),
    (5.9768472, 15.37384),
    (5.586432, 15.4624),
    (5.1927336, 15.53496),
    (4.7964072, 15.59136),
    (4.398112, 15.6316),
    (3.998504, 15.6556),
    (3.598256, 15.66328),
    (3.174672, 15.64504),
    (2.753608, 15.59552),
    (2.33736, 15.51504),
    (1.928216, 15.40384),
    (1.528424, 15.26272),
    (1.140176, 15.0924),
    (0.7656, 14.89384),
    (0.40676, 14.668),
    (0.0656159999999997, 14.41632),
    (-0.25596, 14.14),
    (-0.529624, 13.849632),
    (-0.786664, 13.544448),
    (-1.026272, 13.2254),
    (-1.247712, 12.89348),
    (-1.45028, 12.549728),
    (-1.620536, 12.189768),
    (-1.749744, 11.812216),
    (-1.870432, 11.431856),
    (-1.98252, 11.048872),
    (-2.085968, 10.663464),
    (-2.18072, 10.275832),
    (-2.266728, 9.88616),
    (-2.343952, 9.494656),
    (-2.412336, 9.101512),
    (-2.471864, 8.706928),
    (-2.522504, 8.311104),
    (-2.564224, 7.914248),
    (-2.597, 7.516544),
    (-2.6072, 7.118068),
    (-2.556744, 6.7225376),
    (-2.45212, 6.3377712),
    (-2.29536, 5.9711416),
    (-2.089464, 5.6296776),
    (-1.838376, 5.319928),
    (-1.546912, 5.047824),
    (-1.220656, 4.818576),
    (-0.865872000000001, 4.6366),
    (-0.489352, 4.50536),
    (-0.0983120000000002, 4.427392),
    (10.917848, 4.429296),
    (11.312192, 4.510912),
)

# ------------------------------------------------------------ spec 006: the ground and truncation surfaces

#: the section of its tutorial of the ground surface (that of its tutorial of scaling): 15 vertices in metres,
#: as its example file stores them — a box 7 m wide with an arched roof, x from 44 to 51, y from 51 to 57.659
GROUND_TUTORIAL_SECTION: tuple[tuple[float, float], ...] = (
    (44.0, 56.0), (44.0, 51.0), (51.0, 51.0), (51.0, 56.0), (50.598, 56.492), (50.122, 56.912), (49.585, 57.251),
    (49.0, 57.5), (48.25, 57.606), (47.5, 57.659), (46.75, 57.606), (46.0, 57.5), (45.415, 57.251),
    (44.878, 56.912), (44.402, 56.492),
)
#: its ground surfaces: first the line it types, then that of its DXF moved so that its left end is at (7, 71),
#: the 9 vertices its example file stores
GROUND_TUTORIAL_LINE: tuple[tuple[float, float], ...] = ((25.0, 65.0), (70.0, 65.0))
GROUND_TUTORIAL_DXF: tuple[tuple[float, float], ...] = (
    (86.72, 40.3289999999999), (69.397, 40.3289999999999), (64.422, 51.4129999999999), (54.03, 59.7269999999999),
    (43.0955097653813, 61.9841803416278), (38.348, 66.402), (34.066, 68.481), (20.336, 71.0), (7.0, 71.0),
)
#: the weights (MN, three decimals as its captures give them) of its wedges without the surface, with the line
#: and with the DXF: only the roof wedge [8] changes
GROUND_TUTORIAL_WEIGHTS: dict[str, dict[int, float]] = {
    "none": {1: 5.029, 4: 0.011, 5: 0.011, 8: 4.082},
    "line": {1: 5.029, 4: 0.011, 5: 0.011, 8: 3.341},
    "dxf": {1: 5.029, 4: 0.011, 5: 0.011, 8: 2.157},
}
#: its tutorial of truncation (the quick-start section and joints): the truncation surface it types, the
#: distance of its end truncation planes (m) and the weights (MN) of the roof wedge [8] and the near end wedge
#: [9] before and after; its far end wedge [10] (0.248 MN after) is not taken: decision 9 of spec 006
TRUNCATION_TUTORIAL_LINE: tuple[tuple[float, float], ...] = ((260.0, 321.0), (280.0, 321.0))
TRUNCATION_TUTORIAL_PLANES = 0.5
TRUNCATION_TUTORIAL_WEIGHTS: dict[str, dict[int, float]] = {"before": {8: 1.057, 9: 1.187, 10: 1.187},
                                                            "after": {8: 0.719, 9: 0.538}}

# ------------------------------------------------------------ spec 007: the water in the joints

#: the section of its tutorial of a vertical shaft: the 40 vertices of its example file, a regular polygon of radius
#: 2.5 m from (−2.5, 0), anticlockwise (its file writes them to 15 figures)
SHAFT_TUTORIAL_SECTION: tuple[tuple[float, float], ...] = tuple(
    (2.5 * math.cos(math.pi + k * math.pi / 20.0), 2.5 * math.sin(math.pi + k * math.pi / 20.0)) for k in range(40))
#: its joints (dip, dip direction), all of one property: φ 35°, no cohesion; γ 0.027 MN/m³, γw 0.00981 MN/m³
SHAFT_TUTORIAL_JOINTS = ((60.0, 180.0), (90.0, 60.0), (55.0, 300.0))
#: its results (its captures, three decimals; MN and MPa) by case — (length of the shaft in m, distance of the
#: phreatic surface above the roof end in m) — and wedge: West [2], North East [4], South West [5], East [7]. «dry»
#: is its first capture (length 100 m, no water); with water: FS, resisting and driving force, required support
#: pressure and the water force of each joint; the case (100, 0) gives only the FS
SHAFT_TUTORIAL: dict = {
    "dry": {2: {"fs": 0.742, "weight": 0.068}, 4: {"fs": 0.404, "weight": 0.046}, 5: {"fs": 0.875, "weight": 0.046},
            7: {"fs": 0.490, "weight": 0.068}},
    (10.0, 0.0): {
        2: {"fs": 0.085, "resisting": 0.039, "driving": 0.454, "pressure": 0.046, "water": (0.163, 0.442, 0.100)},
        4: {"fs": 0.065, "resisting": 0.032, "driving": 0.491, "pressure": 0.053, "water": (0.145, 0.436, 0.097)},
        5: {"fs": 0.132, "resisting": 0.054, "driving": 0.413, "pressure": 0.043, "water": (0.089, 0.400, 0.106)},
        7: {"fs": 0.000, "resisting": 0.000, "driving": 0.468, "pressure": 0.050, "water": (0.138, 0.405, 0.163)}},
    (10.0, 10.0): {
        2: {"fs": 0.052, "resisting": 0.072, "driving": 1.373, "pressure": 0.144, "water": (0.465, 1.289, 0.362)},
        4: {"fs": 0.085, "resisting": 0.118, "driving": 1.394, "pressure": 0.151, "water": (0.378, 1.273, 0.300)},
        5: {"fs": 0.107, "resisting": 0.141, "driving": 1.316, "pressure": 0.141, "water": (0.322, 1.236, 0.310)},
        7: {"fs": 0.020, "resisting": 0.028, "driving": 1.388, "pressure": 0.148, "water": (0.439, 1.252, 0.426)}},
    (100.0, 0.0): {2: {"fs": 0.041}, 4: {"fs": 0.092}, 5: {"fs": 0.099}, 7: {"fs": 0.031}},
}
#: the same tutorial finished (its example file: length 10 m, the phreatic surface 90 m above the roof end), the factor
#: of safety its batch calculation writes, four figures (Revision 01, R01-11: the last of the ten depths of the
#: tutorial, applied one after another in «Input Data»)
SHAFT_TUTORIAL_FINISHED_FS = {2: 0.03867, 4: 0.09388, 5: 0.09737, 7: 0.03361}

# ------------------------------------------------------------ spec 008: the field stress

#: the section of its tutorial of field stress: the 15 vertices of its example file (m), a horseshoe 7 m wide with a
#: flat floor, from (44, 56) down the left wall
STRESS_TUTORIAL_SECTION: tuple[tuple[float, float], ...] = (
    (44.0, 56.0), (44.0, 51.0), (51.0, 51.0), (51.0, 56.0), (50.598, 56.492), (50.122, 56.912), (49.585, 57.251),
    (49.0, 57.5), (48.25, 57.606), (47.5, 57.659), (46.75, 57.606), (46.0, 57.5), (45.415, 57.251), (44.878, 56.912),
    (44.402, 56.492))
#: its axis (trend, plunge), joints (dip, dip direction), all of one property (φ 30°, no cohesion nor tensile
#: strength), γ 0.027 MN/m³
STRESS_TUTORIAL_AXIS = (120.0, 0.0)
STRESS_TUTORIAL_JOINTS = ((70.0, 36.0), (85.0, 144.0), (47.0, 264.0))
#: its field (MPa, compression positive; trend, plunge) and the discretisation of its file: 100 elements and 100
#: sample points
STRESS_TUTORIAL_FIELD = {"sigma1": 1.0, "sigma1_trend": 0.0, "sigma1_plunge": 90.0, "sigma2": 0.85, "sigma3": 0.75,
                         "sigma3_trend": 90.0, "sigma3_plunge": 0.0}
STRESS_TUTORIAL_DISCRETISATION = (100, 100)
#: its results (its table, three decimals), by wedge — Floor [1], Lower Right [4], Lower Left [5], Roof [8]: the factor
#: of safety without field stress, with it (the larger, its default), and with «report only the stressed factor of
#: safety»
STRESS_TUTORIAL: dict[int, dict[str, float]] = {
    1: {"without": INF, "with": INF, "stressed_only": 1.337},
    4: {"without": 0.210, "with": 0.729, "stressed_only": 0.729},
    5: {"without": 0.964, "with": 0.964, "stressed_only": 0.746},
    8: {"without": 0.000, "with": 1.165, "stressed_only": 1.165},
}
#: the example of its theory manual (§9): a square tunnel of 5 m towards the North, joints 45/180, 45/060 and 45/300
#: (φ 25°, nothing else), γ 2.7 t/m³ (taken as 27 kN/m³ with stresses ten times its t/m²), and a stress tensor
#: imposed on the faces (t/m², x East, y up, z South): 200, 100, 200. Its roof wedge: 5.208 m³, faces of 5.103 m², a
#: normal stress of 150 on each, a resultant of the stresses (0, −1623.75, 0) and FS 0.46
MANUAL_STRESS_SECTION: tuple[tuple[float, float], ...] = ((-2.5, 0.0), (2.5, 0.0), (2.5, 5.0), (-2.5, 5.0))
MANUAL_STRESS_JOINTS = ((45.0, 180.0), (45.0, 60.0), (45.0, 300.0))
MANUAL_STRESS = {"volume": 5.208, "area": 5.103, "normal_stress": 150.0, "resultant": 1623.75, "fs": 0.46}

# ------------------------------------------------------------ spec 009: the support

#: the example of its theory manual (§7): a square tunnel of 3 m towards the North, joints 45/000, 45/060 and 45/300
#: (φ 35°, nothing else), γ 2.7 t/m³ and a rock bolt of 10 t placed vertically through the centre of the roof wedge,
#: with the cosine efficiency: its roof wedge of 3.375 m³, faces of 5.5114 m², the efficiency 0.7071 and FS 0.933
#: (taken here as 27 kN/m³ and 100 kN: the same ratio)
MANUAL_SUPPORT_SECTION: tuple[tuple[float, float], ...] = ((-1.5, 0.0), (1.5, 0.0), (1.5, 3.0), (-1.5, 3.0))
MANUAL_SUPPORT_JOINTS = ((45.0, 0.0), (45.0, 60.0), (45.0, 300.0))
MANUAL_SUPPORT = {"volume": 3.375, "area": 5.5114, "efficiency": 0.7071, "fs": 0.933}

#: its tutorial of perimeter support (the quick-start tutorial with a pattern of 5 m normal to the boundary from the
#: vertex (277.5, 306) to the vertex (264.5, 303), anticlockwise): the factors of safety of the roof [8], lower left
#: [6] and lower right [3] wedges in its text and its pictures — a mechanically anchored bolt of 0.1 MN with the
#: default spacing of 1.5 × 2.5 m and with 2 × 2 m; then a swellex bolt (0.1, 0.05 MN, 0.12 MN/m) at 2 × 2 m with a
#: layer of shotcrete between the same vertices, of 1 MPa and of 0.5 MPa (10 cm, 0.026 MN/m³)
SUPPORT_TUTORIAL_POINTS = ((277.5, 306.0), (264.5, 303.0))
SUPPORT_TUTORIAL: dict[str, dict[int, float]] = {
    "mechanical 1.5 x 2.5": {8: 0.791, 6: 0.607, 3: 2.511},
    "mechanical 2 x 2": {8: 0.716, 6: 0.565, 3: 2.379},
    "swellex 2 x 2, shotcrete 1 MPa": {8: 3.482, 6: 2.379, 3: 7.695},
    "swellex 2 x 2, shotcrete 0.5 MPa": {8: 2.053, 6: 1.450, 3: 4.927},
}
#: the bolt of its picture of a data tip (the first case): 0.08 m in the wedge (2 %), 4.92 m anchored (98 %), tensile,
#: a support force of 0.088 MN and an efficiency of 0.8754
SUPPORT_TUTORIAL_BOLT = {"inside": 0.08, "anchored": 4.92, "failure": "tensile", "force": 0.088, "efficiency": 0.8754}


#: spec 010: its tutorial of the scaling of wedges, as its finished example file stores it: the section of the tutorial
#: of the ground surface (``GROUND_TUTORIAL_SECTION``), trend 125, plunge 15, tunnel length 10 m (ticked), γ 0.027
#: MN/m³, J1 70/036, J2 85/144, J3 47/264, each with its property of c 0.1 MPa, φ 30° (its text says c = 0: decision 8
#: of the spec); J1 persistence 5 m, J3 trace length 5 m → 3 m; then traces of 4 m of J1 and 2.8 m of J2 for all the
#: wedges and of 2 m of J2 for the roof wedge [8] (its fifth step)
SCALING_TUTORIAL_JOINTS = ((70.0, 36.0), (85.0, 144.0), (47.0, 264.0))
#: the wedge information of its pictures in each step: weight (MN, three decimals), factor of safety and «Scaled By»
#: (the parameter and the joint, None: «NOT scaled»); the end wedges of step 2 say «NOT scaled» though they change
#: (decision 25), and their FS: 104.462 / 83.491 in step 1, 289.024 near in step 2
SCALING_TUTORIAL_STEPS: dict[int, dict[int, tuple[float, float, tuple | None]]] = {
    1: {1: (0.383, math.inf, ("persistence", 1)), 4: (0.083, 9.354, ("persistence", 1)),
        5: (0.083, 10.763, ("persistence", 1)), 8: (0.263, 0.0, ("persistence", 1)),
        9: (0.001, 104.462, None), 10: (0.001, 83.491, None)},
    2: {1: (0.059, math.inf, ("trace_length", 3)), 4: (0.012, 17.447, ("trace_length", 3)),
        5: (0.012, 19.403, ("trace_length", 3)), 8: (0.054, 0.0, ("trace_length", 3)), 9: (0.000, 289.024, None)},
}
#: its third step (the text): the floor and the roof wedges scaled by the trace of J2, the two others by that of J3;
#: its fourth: the roof by the trace of J2 of 2 m
SCALING_TUTORIAL_GOVERNS = {3: {1: ("trace_length", 2), 4: ("trace_length", 3), 5: ("trace_length", 3),
                                8: ("trace_length", 2)},
                            4: {8: ("trace_length", 2)}}
#: the current values of its dialog for all the wedges after the second step: the trace of J3 it reached (3.00994 m
#: for a limit of 3, decision 6) is that of the floor wedge [1], a homothetic one; with it, its volume (m³), weight
#: (MN) and apex height (m)
SCALING_TUTORIAL_FLOOR = {"trace": 3.00994, "volume": 2.17879, "weight": 0.0588274, "apex_height": 1.86393}
#: spec 012, decision 46 (the change of 2026-12-18): its scaling tutorial without its limits (no tunnel length, c 0,
#: φ 30°, γ 27 kN/m³), the three joints of one persistence (3, 1.5 or 6 m), probabilistic with «location dependent
#: scaling»: the weight (kN) of each segment in its probability view, the largest of the scaled wedges that rest on it
#: (three variants of the review, computed in it on 2026-12-13 and read in its view)
POSITION_PERSISTENCE_WEIGHTS = {
    3.0: {1: 58.833, 2: 12.407, 3: 10.437, 4: 14.753, 5: 36.6, 6: 49.829, 7: 54.197, 8: 55.245, 9: 55.245,
          10: 55.245, 11: 55.245, 12: 55.245, 13: 43.92, 14: 33.898, 15: 12.448},
    1.5: {1: 7.221, 2: 1.556, 3: 1.248, 4: 0.717, 5: 2.754, 6: 5.717, 7: 6.666, 8: 7.314, 9: 7.588, 10: 7.588,
          11: 7.588, 12: 6.422, 13: 4.677, 14: 3.506, 15: 1.554},
    6.0: {1: 466.865, 2: 98.59, 3: 97.862, 4: 307.246, 5: 334.805, 6: 336.277, 7: 336.277, 8: 336.277, 9: 336.277,
          10: 336.277, 11: 336.277, 12: 336.277, 13: 336.277, 14: 336.277, 15: 98.7},
}
#: the current values of its dialog in its quick-start tutorial (capture 084): the largest of every wedge (m, m³, MN,
#: m²): traces and persistences of J1, J2, J3
QUICK_START_CURRENT = {"trace": (16.9536, 17.237, 19.3129), "persistence": (14.2462, 17.237, 18.6909),
                       "volume": 89.0237, "weight": 2.40364, "exposed_area": 70.3921, "apex_height": 4.99724,
                       "z_length": 15.7288}
#: spec 010, decision 31 (R01-36 of the review): its quick-start tutorial with a limit of 5 m of the length out of the
#: plane for all the wedges, as its batch calculation writes the floor wedge [1]: volume (m³), length (m) and factor;
#: it stops a little below its limit (decision 6)
QUICK_START_Z_LENGTH_FLOOR = {"limit": 5.0, "volume": 17.06194646158164, "z_length": 4.999278717627011,
                              "factor": 0.6450917592859032}
#: spec 013: its tutorial of the orientations of the tunnel, as its example file stores it: the section of the
#: quick-start tutorial, trend 45, plunge 0, γ 0.027 MN/m³, design FS 1; J1 60/030, J4 50/180, J5 55/005 rough (c 0.01
#: MPa, φ 35°), J2 60/150, J3 60/270 smooth (φ 20°); its block of orientations: trend 0–360 in 36, plunge 0–90 in 9,
#: «All Wedges», every combination
ORIENTATION_TUTORIAL_JOINTS = ((60.0, 30.0, "rough"), (60.0, 150.0, "smooth"), (60.0, 270.0, "smooth"),
                               (50.0, 180.0, "rough"), (55.0, 5.0, "rough"))
#: the picture of its combination analyzer in that tutorial (axis 45/0, «All Wedges»): the largest required pressure
#: of each combination, MPa with three decimals (decision 2 (a) of the spec)
ORIENTATION_TUTORIAL_PRESSURES = {(1, 2, 4): 0.075, (2, 4, 5): 0.051, (1, 2, 3): 0.032, (2, 3, 5): 0.029,
                                  (1, 2, 5): 0.017, (1, 3, 4): 0.013, (3, 4, 5): 0.010, (1, 4, 5): 0.001,
                                  (1, 3, 5): 0.000, (2, 3, 4): 0.000}
#: the rows its analyzer lists for the least factor of safety with every combination (the picture of the tutorial):
#: (combination, trend, plunge), FS 0 (decision 2 (b))
ORIENTATION_TUTORIAL_MIN_FS_ROWS = tuple((1, 0.0, 10.0 * k) for k in range(10)) + ((1, 10.0, 0.0), (1, 10.0, 10.0),
                                                                                  (1, 10.0, 20.0), (1, 10.0, 30.0))
#: the rows of its capture 102 for the least of the largest pressure with every combination, 0 MPa (decision 2 (c)):
#: the first six, then the eight more it shows (six of them had here a falling wedge of less than 2 N until R01-04 left
#: out the negligible wedges as it does: spec 013, decision 39)
ORIENTATION_TUTORIAL_PRESSURE_ROWS = ((5, 0.0, 0.0), (5, 0.0, 10.0), (5, 0.0, 20.0), (5, 0.0, 90.0), (5, 10.0, 0.0),
                                      (5, 10.0, 10.0))
ORIENTATION_TUTORIAL_TINY_ROWS = ((5, 10.0, 20.0), (5, 20.0, 0.0), (5, 20.0, 20.0), (5, 20.0, 30.0), (5, 30.0, 0.0),
                                  (5, 30.0, 20.0), (5, 40.0, 10.0), (5, 40.0, 20.0))
#: the six peaks of the contours of the largest pressure with every combination (capture 104), (trend, plunge) read to
#: the node of the grid (decision 2 (d))
ORIENTATION_TUTORIAL_PEAKS = ((330.0, 50.0), (310.0, 40.0), (300.0, 30.0), (290.0, 20.0), (220.0, 40.0), (240.0, 30.0))

# ------------------------------------------------------------ R01-01 (spec 005, decision 14): end wedges with recesses

#: the section of its example of two intersecting tunnels drawn from a plan: 16 vertices in metres, as its example file
#: stores them — a box 10 m wide from y 30 to 70 and a branch 10 m wide to (78, 48)–(78, 58), joined by two arcs, so
#: two deep recesses; axis 0/90, J1 69.67/036.41, J2 84.53/143.55, J3 48.13/262.10, φ 30°, γ 2.7 t/m³
INTERSECTING_SECTION: tuple[tuple[float, float], ...] = (
    (58.0, 70.0), (48.0, 70.0), (48.0, 30.0), (58.0, 30.0), (58.0, 32.0), (58.623, 33.723), (59.513, 35.325),
    (60.649, 36.763), (62.0, 38.0), (78.0, 48.0), (78.0, 58.0), (62.0, 48.0), (60.776, 47.846), (59.586, 48.172),
    (58.611, 48.928), (58.0, 50.0),
)
INTERSECTING_JOINTS = ((69.67, 36.41, "p1"), (84.53, 143.55, "p1"), (48.13, 262.1, "p1"))
#: its end wedges computed in batch (m², m³, m; INF when stable): the near [9] and far [10] ones
INTERSECTING_END_WEDGES: dict[int, dict] = {
    9: {"exposed_area": 232.8237552864903, "volume": 1037.929776630315, "apex_height": 13.37401901304882, "fs": 0.0, "mode": 'Falling'},
    10: {"exposed_area": 85.92363049717346, "volume": 232.6997758061273, "apex_height": 8.124648869921163, "fs": INF, "mode": 'Stable'},
}
#: its tutorial of the orientations of the tunnel (above) computed in batch for each combination of three of its five
#: joints (axis 45/0): the end wedges of each, in the section of the quick-start tutorial, whose stepped floor is a
#: recess that counts for three of them (1-2-4, 2-3-4 and 2-4-5, the near one)
ORIENTATION_TUTORIAL_END_WEDGES: dict[tuple[int, int, int], dict[int, dict]] = {
    (1, 2, 3): {
        9: {"exposed_area": 48.02790889723838, "volume": 43.98002852657623, "apex_height": 2.747154490152776, "fs": 0.751533727998471, "mode": 'Sliding on J1'},
        10: {"exposed_area": 48.02801923298102, "volume": 43.98018008133401, "apex_height": 2.747157645705191, "fs": 0.6353985330421232, "mode": 'Sliding on J2&J3'},
    },
    (1, 2, 4): {
        9: {"exposed_area": 35.80802842193953, "volume": 58.62771661526222, "apex_height": 4.91183563008104, "fs": 1.149759025275373, "mode": 'Sliding on J1&J2'},
        10: {"exposed_area": 42.6955103452492, "volume": 76.33183085770997, "apex_height": 5.363456033700978, "fs": 1.465694590655745, "mode": 'Sliding on J2&J3'},
    },
    (1, 2, 5): {
        9: {"exposed_area": 32.49244102204102, "volume": 63.06035371615633, "apex_height": 5.822309903404005, "fs": 0.9175630688225787, "mode": 'Sliding on J1'},
        10: {"exposed_area": 32.49147701734182, "volume": 63.05754736992355, "apex_height": 5.822223532919935, "fs": INF, "mode": 'Stable'},
    },
    (1, 3, 4): {
        9: {"exposed_area": 40.96057192729495, "volume": 31.24173257769144, "apex_height": 2.288180885253154, "fs": 0.811416666381093, "mode": 'Sliding on J1'},
        10: {"exposed_area": 40.96359242284962, "volume": 31.24518836149457, "apex_height": 2.288265250686025, "fs": 0.8543574647125803, "mode": 'Sliding on J2&J3'},
    },
    (1, 3, 5): {
        9: {"exposed_area": 15.67833549570787, "volume": 10.73828080702998, "apex_height": 2.054736131264033, "fs": 2.333911392812616, "mode": 'Sliding on J1&J3'},
        10: {"exposed_area": 15.67714089457877, "volume": 10.73705353536451, "apex_height": 2.054657850095253, "fs": INF, "mode": 'Stable'},
    },
    (1, 4, 5): {
        9: {"exposed_area": 29.10001569237647, "volume": 39.63549076673621, "apex_height": 4.086130865260321, "fs": 0.9774073085829974, "mode": 'Sliding on J1'},
        10: {"exposed_area": 29.10058217899496, "volume": 39.63664814156567, "apex_height": 4.086170637182978, "fs": INF, "mode": 'Stable'},
    },
    (2, 3, 4): {
        9: {"exposed_area": 34.26736025399441, "volume": 423.3458598225843, "apex_height": 37.06260330688302, "fs": INF, "mode": 'Stable'},
        10: {"exposed_area": 39.57079503095883, "volume": 525.3352043782361, "apex_height": 39.82749428972589, "fs": 1.451369846642298, "mode": 'Sliding on J1&J3'},
    },
    (2, 3, 5): {
        9: {"exposed_area": 23.17479917005403, "volume": 12.31484967074357, "apex_height": 1.594169111936322, "fs": 1.153550144055568, "mode": 'Sliding on J3'},
        10: {"exposed_area": 22.77604622308718, "volume": 11.99838101454228, "apex_height": 1.58039471342271, "fs": 0.635398533042145, "mode": 'Sliding on J1&J2'},
    },
    (2, 4, 5): {
        9: {"exposed_area": 34.87032891467243, "volume": 82.04857710376322, "apex_height": 7.058887569246814, "fs": 2.15618020793388, "mode": 'Sliding on J1&J3'},
        10: {"exposed_area": 41.543588317596, "volume": 106.6947369187058, "apex_height": 7.704780056771516, "fs": 1.451380599199761, "mode": 'Sliding on J1&J2'},
    },
    (3, 4, 5): {
        9: {"exposed_area": 22.06930393537186, "volume": 11.04293616832246, "apex_height": 1.501126116256363, "fs": 1.186717612530804, "mode": 'Sliding on J3'},
        10: {"exposed_area": 22.07314369309461, "volume": 11.04581827397732, "apex_height": 1.501256698306899, "fs": 0.8151296108503517, "mode": 'Sliding on J1&J2'},
    },
}


# ------------------------------------------------------------ its tutorial of automation from a spreadsheet (R01-29)

#: the section of its tutorial of deterministic automation: a circle of radius 10 m, 40 vertices every 9°,
#: anticlockwise from (-10, 0), as its base file stores them
AUTOMATION_TUTORIAL_SECTION: tuple[tuple[float, float], ...] = tuple(
    (10.0 * math.cos(math.radians(180.0 + 9.0 * k)), 10.0 * math.sin(math.radians(180.0 + 9.0 * k))) for k in range(40))
#: its base file: three joints, one property (c 0.1 MPa, φ 35°, no tensile strength, waviness 0, a constant water
#: pressure of 0), trend 0, plunge 0, γ 0.027 MN/m³, γw 0.00981 MN/m³, the end wedges computed
AUTOMATION_TUTORIAL_JOINTS = ((45.0, 180.0), (45.0, 60.0), (45.0, 300.0))
#: its sheet, a row per tunnel (MPa, MN/m³, degrees): trend, plunge, γ, J1 dip and dip direction, J2, J3, cohesion,
#: friction angle, tensile strength, waviness, water pressure
AUTOMATION_TUTORIAL_CASES: dict[str, tuple[float, ...]] = {
    "Tunnel A": (0.0, 20.0, 0.026, 45.0, 180.0, 45.0, 60.0, 45.0, 300.0, 0.1, 25.0, 0.0, 10.0, 0.1),
    "Tunnel B": (45.0, 20.0, 0.026, 30.0, 30.0, 70.0, 170.0, 60.0, 280.0, 0.0, 30.0, 0.0, 10.0, 0.2),
    "Tunnel C": (90.0, 20.0, 0.026, 50.0, 25.0, 55.0, 100.0, 45.0, 50.0, 0.0, 35.0, 0.2, 10.0, 0.3),
}
#: its results of the sheet («Results.xlsx» of the tutorial, all their figures): factor of safety and required
#: support pressure (MPa) of some wedges of each tunnel (INF: stable)
AUTOMATION_TUTORIAL_RESULTS: dict[str, dict[int, tuple[float, float]]] = {
    "Tunnel A": {1: (0.0, 0.08229585953783586), 2: (0.0, 0.09685628506580127), 8: (0.0, 0.1186163089055352),
                 9: (0.6103458825132031, 0.04042852411155894), 10: (0.0, 0.09856764019559745)},
    "Tunnel B": {1: (0.0, 0.1988463069038034), 6: (0.0, 0.2111263547349907), 8: (0.0, 0.2011556975277342),
                 9: (0.04192613324385286, 0.1924469517495477)},
    "Tunnel C": {2: (1.457959152481733, 0.0), 3: (1.073552037261273, 0.0), 7: (INF, 0.0),
                 9: (3.362529204321468, 0.0)},
}

#: its tutorial of importing joints of the stereonet program (spec 012, decision 47; R01-33): the K of Fisher of its
#: three sets, as its model of the tutorial stores them after importing the file of the stereonet program of its
#: examples (four decimals, the option «K»), in the order of the sets
IMPORT_TUTORIAL_FISHER_K = (78.0566, 50.7021, 68.3342)

#: R01-03 of the review (spec 005, decision 17): wedges with a long thin tail along an edge of their pyramid almost
#: parallel to the axis, as its batch calculation gives them («Results.xlsx», all their figures): its model of joint
#: combinations (the section and the five joints of its tutorial of joint combinations, axis 088/00, γ 0.0265 MN/m³) and
#: that tutorial (axis 060/00). Key: (trend of the axis, combination, wedge); volume (m³), z-length (m) and, per joint of
#: the combination, persistence and trace length (m)
TAIL_WEDGES: dict[tuple[float, tuple[int, int, int], int], dict] = {
    (88.0, (1, 2, 4), 3): {"volume": 2.970231481668624, "z_length": 358.0245630976053,
                           "persistence": (358.9035486299541, 2.242520249288538, 358.9035486299541),
                           "trace": (358.2329825627487, 1.840346418004716, 357.6030613312464)},
    (88.0, (1, 2, 4), 6): {"volume": 24.93526744456221, "z_length": 104.8228977473562,
                           "persistence": (106.230598863979, 4.914146194885299, 106.230598863979),
                           "trace": (104.866434438074, 4.094748262858809, 103.6592457699374)},
    (88.0, (1, 3, 4), 1): {"volume": 2.447091208456559, "z_length": 357.2564014170558,
                           "persistence": (356.7401105843705, 2.242520249288536, 357.5042546643838),
                           "trace": (356.743291955185, 1.864217945228114, 357.6030613312464)},
    (88.0, (1, 4, 5), 2): {"volume": 4.011884906544333, "z_length": 361.7413421567916,
                           "persistence": (362.5841242498167, 362.5841242498167, 6.104295323466181),
                           "trace": (361.950954971652, 358.3513900142485, 5.478106182938876)},
    (88.0, (1, 2, 5), 2): {"volume": 9241.557414076215, "z_length": 31.61762536427742,
                           "persistence": (232.1513653572147, 232.1513653572151, 230.4090782925005),
                           "trace": (30.77769252776373, 29.04470253581584, 38.20326942839312)},
    (60.0, (1, 2, 4), 3): {"volume": 1.114408570972343, "z_length": 22.93324335381267,
                           "persistence": (27.23619782655, 4.458404743974636, 27.23619782655),
                           "trace": (26.21627081621178, 3.760061960641415, 27.78013101226151)},
    (60.0, (1, 4, 5), 2): {"volume": 72.37322029746159, "z_length": 30.79645156735936,
                           "persistence": (38.92487606256488, 38.92487606256488, 27.16803086999974),
                           "trace": (34.86072116715965, 40.38328177764912, 21.96938960382925)},
    (60.0, (2, 4, 5), 6): {"volume": 1.314046288659652, "z_length": 10.76308933794423,
                           "persistence": (5.199678196383459, 12.53601601902713, 9.219915499017509),
                           "trace": (5.216695042321544, 12.60315076538762, 7.7383582225812)},
}
#: the unit weight of the rock of its model of joint combinations (kN/m³)
TAIL_MODEL_UNIT_WEIGHT = 26.5

#: R01-03 (spec 005, decision 17): its cavern example — a cavern with a crane-beam recess, 17 vertices in metres as its
#: file stores them, axis 000/00, joints 60/030, 60/150 and 60/270 (the third parallel to the axis), φ 30°, γ 2.7 t/m³
#: (26.477955 kN/m³) — and the perimeter wedges whose third joint ends at a vertex of the section, as its batch calculation
#: gives them (the trace of J3 is the length of its edge on the vertical of that vertex: its z-length)
CAVERN_SECTION: tuple[tuple[float, float], ...] = (
    (45.5314, 55.2173), (45.5652, 55.0483), (45.5652, 50.772), (48.4894, 50.772), (48.4894, 51.1777),
    (48.5908, 51.4988), (49.0133, 51.4988), (49.0133, 54.9638), (49.0471, 55.4202), (48.8274, 55.8596),
    (48.3879, 56.2484), (47.7964, 56.4512), (47.1372, 56.5526), (46.647, 56.485), (46.1906, 56.316),
    (45.8019, 55.9949), (45.5652, 55.623))
CAVERN_JOINTS = ((60.0, 30.0), (60.0, 150.0), (60.0, 270.0))
CAVERN_UNIT_WEIGHT = 26.477955
CAVERN_WEDGES: dict[int, dict] = {
    1: {"volume": 3.970802448978105, "z_length": 4.950589593052181,
        "persistence": (4.306357646516278, 4.306357646516278, 4.950589593052181),
        "trace": (4.785274482850539, 4.785274482850539, 4.950589593052181)},
    2: {"volume": 9.705575549586811, "z_length": 6.467999999999999,
        "persistence": (5.83017641242527, 5.83017641242527, 6.467999999999999),
        "trace": (5.835207039873396, 5.835207039873396, 6.467999999999999)},
    7: {"volume": 6.370486657796649, "z_length": 5.610650283297598,
        "persistence": (5.551547033968711, 5.551547033968711, 5.610650283297598),
        "trace": (5.830415381045146, 5.830415381045146, 5.610650283297598)},
    8: {"volume": 1.216402070318481, "z_length": 4.093239876349799,
        "persistence": (3.542232858146829, 3.542232858146829, 4.093239876349799),
        "trace": (3.857226624873599, 3.857226624873599, 4.093239876349799)},
}

#: R01-03 (spec 005, decision 17): sample 936 of its probabilistic tutorial of importing joints (the section of the
#: tutorial of joint combinations, axis 000/00, φ 35°, γ 0.027 MN/m³): the joints of the sample (dip, dip direction) and its
#: wedge [2] (code 001) as its table of samples gives it («Results.csv»). Its region has a spike 6 µm wide and 0.43 m long
#: along a side of the cone, which this program leaves out (decision 17): the volume and the factor of safety are compared,
#: the lengths are those of the wedge with the spike
SPIKE_SAMPLE = {"joints": ((41.65093108599779, 265.0605025525587), (85.24078731980836, 326.6965759938799),
                           (61.24611594394433, 36.60891929029438)),
                "wedge": 2, "volume": 0.3954186639829472, "fs": 0.7872521014414541, "z_length": 2.257151226566438,
                "persistence": (2.37644240477931, 4.126209999433791, 4.075609856880289),
                "trace": (2.477774474568128, 4.632274394461925, 4.265215289914476)}

# ------------------------------------------------------------ R01-04 (spec 005, decision 19): negligible wedges

#: its least wedge: of the 470 701 wedges with a volume in all its results of the review (batch, variants and
#: probabilistic tables), the smallest measures 1.00016e-4 m³; none is smaller than 1e-4 m³ (m³)
NEGLIGIBLE_LEAST_KEPT = 1.000162340420163e-4
#: the wedges of its model of joint combinations (axis 088) and of its tutorial of joint combinations (axis 060) that
#: it does not give, (trend, combination, wedge): here of 2.9e-7 to 9.6e-5 m³ (rule 1: they are not in its results)
NEGLIGIBLE_LEFT_OUT = ((88.0, (1, 2, 3), 7), (88.0, (1, 2, 5), 6), (88.0, (1, 2, 5), 8), (88.0, (1, 3, 5), 6),
                       (88.0, (2, 3, 4), 4), (88.0, (2, 4, 5), 6), (88.0, (3, 4, 5), 7), (60.0, (1, 2, 5), 8),
                       (60.0, (2, 4, 5), 7))
#: the smallest wedges of those two models that it gives, with their volume as its batch calculation gives it (m³)
NEGLIGIBLE_KEPT = {(60.0, (1, 4, 5), 3): 0.0001762601119912411, (88.0, (3, 4, 5), 2): 0.0002171951311372572,
                   (60.0, (2, 3, 4), 1): 0.0009105564810992922}
