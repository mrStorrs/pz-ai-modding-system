"""Independently verified, pixel-identical renamed Willowbrook source sprites."""

import community_computers
import community_flower_barrels
import community_flower_containers
import community_garden_art
import community_garden_fencing
import community_garden_gnomes
import community_garden_objects2
import community_garden_spades
import community_garden_step_ladder
import community_junkstacks1
import community_musical_instruments
import community_orange_bicycle
import community_plant_containers1
import community_plant_containers2
import community_recording_towers
import community_red_lawnmower
import community_safes
import community_stacked_wooden_cases
import community_wheelbarrows
import community_wooden_containers
import community_yellow_lawnmowers

ROUTES = {}
ROUTES.update(
    {
        name: (community_computers.make, peer, digest)
        for name, (peer, digest) in {
            "ZDRandomFurniture02_28": (
                "DylansRandomFurniture02_28",
                "d0384e00ac419a68983b664156116ef5b915f04813ceb383af1267be68ce091e",
            ),
            "ZDRandomFurniture02_29": (
                "DylansRandomFurniture02_29",
                "7a6a9c135de8d81a53a70ec9ca1ccaa49091125ee08b92ee5e3d5883d7dffea2",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_flower_barrels.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_38": (
                "DylansGardenStuff01_38",
                "92aba88399a65aad7fa54d9647c6fb52091f79d21f31b702502f5d8481c5cd65",
            ),
            "ZDGardenStuff01_39": (
                "DylansGardenStuff01_39",
                "85356b43840ccf9b3e56ea8153011fd9fc88642e1cd93c2f6f530ee6eeb550c3",
            ),
            "ZDGardenStuff01_40": (
                "DylansGardenStuff01_40",
                "10bed5b42948917f4d18dda44ffae6d005d18ce3fc67fac365ee179fea9a4708",
            ),
            "ZDGardenStuff01_41": (
                "DylansGardenStuff01_41",
                "fa4eef484d980f890f4ae8bb96cd56dd2193a0da3dbd0b88e3c175f681614a45",
            ),
            "ZDGardenStuff01_42": (
                "DylansGardenStuff01_42",
                "40a3bb88d6988ccea150ee5909de32d5f0d73bd9f87bf57621c614177ad39384",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_flower_containers.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_30": (
                "DylansGardenStuff01_30",
                "98a9dcbd8adfccd1d4b12dd0a863da8120a6a43033de289fc425ae7acf5c194d",
            ),
            "ZDGardenStuff01_31": (
                "DylansGardenStuff01_31",
                "f752f96e4849ef9f0b78a4e01b3caed8ebdf622c4b408d177f14380481d40ccf",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_garden_art.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff02_39": (
                "DylansGardenStuff02_39",
                "fc326804773e99d8cc9ff7b990c72aae7fe4672cd2465f9e0af62102b545005a",
            )
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_garden_fencing.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff02_10": (
                "DylansGardenStuff02_10",
                "bda5cedaebc99aa5294a160558b101cbc2d06936ac7fdad6793c17a4bdeea692",
            ),
            "ZDGardenStuff02_11": (
                "DylansGardenStuff02_11",
                "1e9b2782db77e76e6bb76e2b0ee10915a1602b883f3e1aa2b9164dfb5fcdf0ae",
            ),
            "ZDGardenStuff02_12": (
                "DylansGardenStuff02_12",
                "7618356309a931aaab10e6bdc4cf3d520754bf6ef5bf9df1d7f281627997477e",
            ),
            "ZDGardenStuff02_13": (
                "DylansGardenStuff02_13",
                "4c6de69ac3a6632c17b7121337b22a44eb3b46b62ff710c9832b6474e4864b50",
            ),
            "ZDGardenStuff02_8": (
                "DylansGardenStuff02_8",
                "62fe0fa6ae4c70bd5847b630fc5c447df7b3b89c9f311afb2f606c52dd4ff601",
            ),
            "ZDGardenStuff02_9": (
                "DylansGardenStuff02_9",
                "624762dced1301bcbbcba0c39a4926d00e1307874f8517ee3a0b1daee8589a7f",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_garden_gnomes.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_34": (
                "DylansGardenStuff01_34",
                "b1301c9b62e19c9bc7fff01b7ae6a39fee25d5de1f86c607cfbfe824933123e5",
            ),
            "ZDGardenStuff01_35": (
                "DylansGardenStuff01_35",
                "8577c5a50ed0dfeb739ca1e3a8d52741197d6731f767e6e2864b37dce9476a9a",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_garden_objects2.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff02_48": (
                "DylansGardenStuff02_48",
                "930c6a01eab60a7fecc258d836b651d1783a67ef594e35e28f0d9c4aa2b74b96",
            ),
            "ZDGardenStuff02_53": (
                "DylansGardenStuff02_53",
                "1a04fcb68548e23dd048fc5674ab36148a245ec80e5d2e140e5c06f6ba9c55e5",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_garden_spades.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_36": (
                "DylansGardenStuff01_36",
                "58ed6b7dcb0091ad367ceeb4d46733b543beecd0f3f28316138dc68e6273de17",
            ),
            "ZDGardenStuff01_37": (
                "DylansGardenStuff01_37",
                "db1673ab46453e7ef75afee807b392e1497d7575078fef4767d873343f3ac81d",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_garden_step_ladder.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_43": (
                "DylansGardenStuff01_43",
                "99f9e10d42370745f84137629a33ed1d799c2000e483e589dbf80cd71c9d48ea",
            ),
            "ZDGardenStuff01_44": (
                "DylansGardenStuff01_44",
                "8aa989be0fa25ed8dbaa0c6769b205e825526f1b5a953cef49641c23eec7ac75",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_junkstacks1.make, peer, digest)
        for name, (peer, digest) in {
            "ZDJunkstacks01_0": (
                "DylansJunkstacks01_0",
                "d12f65f83f32b4308b2e9f242adc25c9552785d7858ec0b6b4bc5500efa26e69",
            ),
            "ZDJunkstacks01_1": (
                "DylansJunkstacks01_1",
                "406d095b3d217cc93986147d6eda3b4fdd11e8ca5dc86edc77bd5ec1b9c8b160",
            ),
            "ZDJunkstacks01_10": (
                "DylansJunkstacks01_10",
                "350843a71b4375f3454637ce772a820f889cf46a949c0841dbb423f8b2ae85b7",
            ),
            "ZDJunkstacks01_11": (
                "DylansJunkstacks01_11",
                "828e400e1a193cfed00874e7101164b557c80ab92897d571f827fab729e2f321",
            ),
            "ZDJunkstacks01_12": (
                "DylansJunkstacks01_12",
                "45beb78cd1c9c97a3e26034a4d4469eadbaa1b5f15eb3a47d13fd4d89b0b7488",
            ),
            "ZDJunkstacks01_13": (
                "DylansJunkstacks01_13",
                "a7f557b28a6a771ce9b2b7b6aeb1b7a2d81dddb7e5029b2e540fbad5bad70cbd",
            ),
            "ZDJunkstacks01_14": (
                "DylansJunkstacks01_14",
                "4a5c0521d189093218b3917f7760e647e4c839134d53df89e8b6bfd69d1b077f",
            ),
            "ZDJunkstacks01_15": (
                "DylansJunkstacks01_15",
                "0a33233fd8603557e8a4c863de0386d503183c2c7391efb7c14af8197cd89e7b",
            ),
            "ZDJunkstacks01_16": (
                "DylansJunkstacks01_16",
                "ecc1f8b07f61d26a33b39838c2b2989010d9f56b238a13d6d9df94cf774402c2",
            ),
            "ZDJunkstacks01_17": (
                "DylansJunkstacks01_17",
                "aaa75b674d51364cefcba1310dcd34cb39e6a37d75eb6eaf780b6ee71dddd0fe",
            ),
            "ZDJunkstacks01_18": (
                "DylansJunkstacks01_18",
                "8567f76b482a2d754894bb5747fb19193467aef5088c6442264eab3698143bbd",
            ),
            "ZDJunkstacks01_19": (
                "DylansJunkstacks01_19",
                "1cccd17df47dbf0d72da9c6d9ea41353309847c51838babfed73b989d350f299",
            ),
            "ZDJunkstacks01_2": (
                "DylansJunkstacks01_2",
                "73e4c4e25b4c546e7f1410f4c255783b74ffa041d5a9eef4955f2dee52be0897",
            ),
            "ZDJunkstacks01_20": (
                "DylansJunkstacks01_20",
                "0c8e5fed50b034fff944c281b88a6b27870049b04a1cd3efc906c059a7f29875",
            ),
            "ZDJunkstacks01_21": (
                "DylansJunkstacks01_21",
                "900824c4f7a710842ebeb89b6b0c35ffc62e012ec008183ffb7d29c6819581fa",
            ),
            "ZDJunkstacks01_22": (
                "DylansJunkstacks01_22",
                "6419d81b72ceebbe5a91f08523ef8ca3011d99cd24259d48f13961546437dd07",
            ),
            "ZDJunkstacks01_23": (
                "DylansJunkstacks01_23",
                "90c9db50f88a071b884afea57467f3819d481d0837eadb8b1b8608ca60d22189",
            ),
            "ZDJunkstacks01_24": (
                "DylansJunkstacks01_24",
                "c466c4f39e6c7d105ccc23cd255c91a4d374a74a6444f9ec034f80a22d1047fc",
            ),
            "ZDJunkstacks01_25": (
                "DylansJunkstacks01_25",
                "b512d94d7d38c688bd2329a1436cd8a07c766b0693f0b624f20e278e1ed6b34c",
            ),
            "ZDJunkstacks01_26": (
                "DylansJunkstacks01_26",
                "1ded620625aebb2e63a83ce0817ae80d3d5263ce59efff886b3ca3fc0eaccadb",
            ),
            "ZDJunkstacks01_27": (
                "DylansJunkstacks01_27",
                "f5e58c04bb921e7eb056b7be2712b4bc5cacb8cd3581e7802edd39f77e5cf62b",
            ),
            "ZDJunkstacks01_28": (
                "DylansJunkstacks01_28",
                "4081ad9f8c25b415b6092022eec9ead75eb997721c7d675fb190a334a8399abf",
            ),
            "ZDJunkstacks01_29": (
                "DylansJunkstacks01_29",
                "9ceca4b8a37ba05ebc8a58edbdb18588da21bbaab16d5f96b0ad785de7c17528",
            ),
            "ZDJunkstacks01_3": (
                "DylansJunkstacks01_3",
                "8f5b2b47d1e211616427d84f4b1185f2dc41b55a12b20baab85b4cd7f040e4e6",
            ),
            "ZDJunkstacks01_30": (
                "DylansJunkstacks01_30",
                "de48e78ce8cd3998303f5e2fc75ae595fff064996eb43e499935ae223ba127e7",
            ),
            "ZDJunkstacks01_31": (
                "DylansJunkstacks01_31",
                "19bca4a605fd300878caa820897b003c6ee8730d9f1c248948d01705c0542bef",
            ),
            "ZDJunkstacks01_32": (
                "DylansJunkstacks01_32",
                "551e16edf570b23ca230713d77855dc106f911a384521b89a7ea0c98931091bd",
            ),
            "ZDJunkstacks01_33": (
                "DylansJunkstacks01_33",
                "d80d5b1736dd512e2e6cddace034324bffec660ebfcfeb56236803d79635e143",
            ),
            "ZDJunkstacks01_34": (
                "DylansJunkstacks01_34",
                "63a4670e38c16f0bfe2d903f3124047d7888511ca5caeef6a382cc8c5c360844",
            ),
            "ZDJunkstacks01_35": (
                "DylansJunkstacks01_35",
                "7426a857de1bfca3d4f2fdb4a7bfdc92445fdb852adbc0eb98910e73eaac0fec",
            ),
            "ZDJunkstacks01_36": (
                "DylansJunkstacks01_36",
                "0a7ae4528e249f0d22af849549a67fcfdd86abf2ff389b54cc8bbcae929ac5b9",
            ),
            "ZDJunkstacks01_37": (
                "DylansJunkstacks01_37",
                "c6d261a32d38230eaae2dd978ea2f1dfa512683b1f4d753ee4df8265b5f403fc",
            ),
            "ZDJunkstacks01_38": (
                "DylansJunkstacks01_38",
                "8c4dd70175d715dd9c247f583d718ee2ba06409e36b1a79565330754cdcc8fa9",
            ),
            "ZDJunkstacks01_39": (
                "DylansJunkstacks01_39",
                "2401bcfc0062606c27d011bb87b88015b800c3381bb6f836847d0e412e8c294f",
            ),
            "ZDJunkstacks01_4": (
                "DylansJunkstacks01_4",
                "5f7f23bff371a939ef43e20191c187d906d465bc2c16e4e1e1e74c4347dfe48c",
            ),
            "ZDJunkstacks01_40": (
                "DylansJunkstacks01_40",
                "96dd756f28eb34cdc760f616ffe7762bd7f68604387da55215cf978215e6f4cc",
            ),
            "ZDJunkstacks01_41": (
                "DylansJunkstacks01_41",
                "859fae1fe7d544549b4780b31a19125a061eb753b7990847539c53f13d598e5d",
            ),
            "ZDJunkstacks01_42": (
                "DylansJunkstacks01_42",
                "e9b51674cdd5477b38c62849515f1115d0ff5eea2e26ce6b5d7d9afd5aec3707",
            ),
            "ZDJunkstacks01_43": (
                "DylansJunkstacks01_43",
                "e52fa4914a2b3c26c88236356dcf5dc0f46461d1c11d05ce8c85526bbfa0a53b",
            ),
            "ZDJunkstacks01_44": (
                "DylansJunkstacks01_44",
                "9db43508cd1d75f1cf36391ad562f855bcd8b868bdb642ac94f23b6283cd9cf9",
            ),
            "ZDJunkstacks01_45": (
                "DylansJunkstacks01_45",
                "f2968df0bf802c320ce369b5996473411cd79a207fb1644775e05f951b33c369",
            ),
            "ZDJunkstacks01_46": (
                "DylansJunkstacks01_46",
                "955b308b876a5afdb1ba2050ef48bd1e5f5cf1e18ee0060ee7bf239bcf720ec6",
            ),
            "ZDJunkstacks01_47": (
                "DylansJunkstacks01_47",
                "aaa88330822765d6977564fb9766980bc74b87ea55cd1b08fec64a394b2a861a",
            ),
            "ZDJunkstacks01_48": (
                "DylansJunkstacks01_48",
                "3acd917c958b06fcfe744070d7f4a3c7cff8b5796440a0f60743ab5519352bff",
            ),
            "ZDJunkstacks01_49": (
                "DylansJunkstacks01_49",
                "cdf313460ff84326c5c7abb33398e2d51f688129faa93b1cbf1bbc7da9cb175a",
            ),
            "ZDJunkstacks01_5": (
                "DylansJunkstacks01_5",
                "e45dc2850de04a6abc8a96826aa4fa4e016dfb5c2bcc63a27c69d3bbaa2d8b3d",
            ),
            "ZDJunkstacks01_50": (
                "DylansJunkstacks01_50",
                "220c5268a8ae60e2381d16cb504f7c9479ecbf56525c809573b382976ad46082",
            ),
            "ZDJunkstacks01_51": (
                "DylansJunkstacks01_51",
                "22f5d81acfc76393d5f19c3195563f2a2efa2e8a79ebe37094327ec4de75dc29",
            ),
            "ZDJunkstacks01_52": (
                "DylansJunkstacks01_52",
                "c7f03b4ead9aa30ba574cdd5a6d6c254f1533d6aa225b9c07177c5c3850a1998",
            ),
            "ZDJunkstacks01_53": (
                "DylansJunkstacks01_53",
                "cc877bb7799912b70aa6aafc98131c9b955eced425d787c489c8b32b4c077d97",
            ),
            "ZDJunkstacks01_54": (
                "DylansJunkstacks01_54",
                "57c0fd395a6322748e2b6c7ffaa995b62272ba943828886c3997882f75e795b7",
            ),
            "ZDJunkstacks01_55": (
                "DylansJunkstacks01_55",
                "52dbb9fd9513574131de5a3f79d5cdee90044b7a2f405252670742b480b2a0f6",
            ),
            "ZDJunkstacks01_56": (
                "DylansJunkstacks01_56",
                "802663cc227f65c09757b9b70442f6e4199595627f458caa0dfb23d01866a16e",
            ),
            "ZDJunkstacks01_57": (
                "DylansJunkstacks01_57",
                "b2b431cc710c13f52b777abe2bdcdf0afc77b369231c28d1ad5e17077dc8d75e",
            ),
            "ZDJunkstacks01_58": (
                "DylansJunkstacks01_58",
                "f6780cc73666e4793b8b077d2a972afd0a3ca8e0b5e350a65d279c8b35a1af95",
            ),
            "ZDJunkstacks01_59": (
                "DylansJunkstacks01_59",
                "0c436259029f77f357acd48d452741c1bfdf8f8aa3716eaf1ad1767236b0a392",
            ),
            "ZDJunkstacks01_6": (
                "DylansJunkstacks01_6",
                "3f14fc1ab8e5cd3282812129a8075465bd05e0abe98d73131fe6364ac78d7cc7",
            ),
            "ZDJunkstacks01_60": (
                "DylansJunkstacks01_60",
                "6e1b6e3d3a692a4cdeeb6e98ffa2b7e441a82f0985c73a838e05add08880ed0c",
            ),
            "ZDJunkstacks01_61": (
                "DylansJunkstacks01_61",
                "6e104037b02b6d3f110d59d64dacc14d11d9996f400d4fe25ff5d250aad6607e",
            ),
            "ZDJunkstacks01_62": (
                "DylansJunkstacks01_62",
                "189ec1c5026fa14a4eb6ce4745d83ff759ec8ef3b65c3aedb76f634b0733146c",
            ),
            "ZDJunkstacks01_63": (
                "DylansJunkstacks01_63",
                "9c5d6643773dced2138955ac6bd4d11293a2ec68f90ded367e55970e6f0363a3",
            ),
            "ZDJunkstacks01_7": (
                "DylansJunkstacks01_7",
                "b4a40de3993b86b5754ddb18256b693a27c11952a429493373114169470e0e4b",
            ),
            "ZDJunkstacks01_8": (
                "DylansJunkstacks01_8",
                "dda238114aaa83d784a4bf17b54a11b60471130f7eb78cb0e39ed08cce88fc01",
            ),
            "ZDJunkstacks01_9": (
                "DylansJunkstacks01_9",
                "094af1cfeee52d5e8b4b54f1288a9b1c50b26b1a479b227de2d7e32a80807e80",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_musical_instruments.make, peer, digest)
        for name, (peer, digest) in {
            "ZDClutter01_4": (
                "DylansClutter01_4",
                "59ec0db060c778400e4788e2addf3c452df363041c92b5cebca642ce3fbc56a8",
            ),
            "ZDClutter01_5": (
                "DylansClutter01_5",
                "91205016805dcf3e6e18fe867871c03f5fc75c0e45fc8102db7233f728437c3f",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_orange_bicycle.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_48": (
                "DylansGardenStuff01_48",
                "a279e548bffd9030eb7ad6fcc88fdf786b1b3cce1d01a6030180d7f1bf1ef124",
            ),
            "ZDGardenStuff01_49": (
                "DylansGardenStuff01_49",
                "b53fde04ac99837b1380da582b255f1f29d5862c113bcac7b15a9571d3e5cfe7",
            ),
            "ZDGardenStuff01_50": (
                "DylansGardenStuff01_50",
                "45c9f6ba0b614f33b4d6b08652470423d971de34da18d16b5e4ec46fdd856fe1",
            ),
            "ZDGardenStuff01_51": (
                "DylansGardenStuff01_51",
                "efb4a827ecf35b1d1a779af230e065374e4f79547d2f986a5b0f2bec9531eb8f",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_plant_containers1.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_20": (
                "DylansGardenStuff01_20",
                "6967dc8eae23531ea0357f0393fef21cadf12719861fe3b5f550ab86db6ad3ce",
            ),
            "ZDGardenStuff01_22": (
                "DylansGardenStuff01_22",
                "f46e07ec64068ef31b400b999e1e08b60728e61c2549991b28f9bed0fc91f501",
            ),
            "ZDGardenStuff01_23": (
                "DylansGardenStuff01_23",
                "cbadcf8929c9ccf5cf88e5ea7557316463e1c8c04366c698d193fd70bc8c8b08",
            ),
            "ZDGardenStuff01_24": (
                "DylansGardenStuff01_24",
                "5278433b0905ed3694b51bf28654639cc6f44460a47fb47b23461897f46c0653",
            ),
            "ZDGardenStuff01_25": (
                "DylansGardenStuff01_25",
                "0bfcf5ac184fc854d1d6cc10626ab5cefcbf056c64e79e9c7deded2a0d422def",
            ),
            "ZDGardenStuff01_26": (
                "DylansGardenStuff01_26",
                "38deec015c42a95dd6fcfb24291b39ba0f9648ab197a83da287c063a65d67179",
            ),
            "ZDGardenStuff01_27": (
                "DylansGardenStuff01_27",
                "f0978f177f18f0f403fc599690855b51cdcf2dfa33d628aac18a7e208e39f02d",
            ),
            "ZDGardenStuff01_28": (
                "DylansGardenStuff01_28",
                "36f0886ad5d1bf582dd4cd5bf35808afbc40c4949e46dac7d9c32d8051f18a85",
            ),
            "ZDGardenStuff01_29": (
                "DylansGardenStuff01_29",
                "6a5dd11f296e979e9c9ba37adda7dd71f7ca08ffcbd71ec8476fb3b23b36ebad",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_plant_containers2.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff02_14": (
                "DylansGardenStuff02_14",
                "be86de96a50783f64153fe0bc1e998cd758cd890e81850fd7d271f42c67e34d3",
            ),
            "ZDGardenStuff02_15": (
                "DylansGardenStuff02_15",
                "a7e0ad3e1d1b19b39e1fe5bd95cf56b8b4d165175cec1f086bd550bafce71fe6",
            ),
            "ZDGardenStuff02_2": (
                "DylansGardenStuff02_2",
                "776bac4f2c2408fee22a2a7fb263b4e2fac21c4590862f1fd089ee928308ee0d",
            ),
            "ZDGardenStuff02_3": (
                "DylansGardenStuff02_3",
                "b3260f958d7cfbff65e88deae3572bb35cbd123198b35d19d3e5efb6ceb8989b",
            ),
            "ZDGardenStuff02_4": (
                "DylansGardenStuff02_4",
                "10758040e7795af1cc9771f02feb28949bc3a7b2087c8325423edd22afc0fdad",
            ),
            "ZDGardenStuff02_5": (
                "DylansGardenStuff02_5",
                "4be43a04374d50b5db06da6bd6931e3353a9e4704af5e0f06bb8b69e3cd06f63",
            ),
            "ZDGardenStuff02_6": (
                "DylansGardenStuff02_6",
                "dc2832e9995c932d7b8d8c4d019b7e68ecd83a950d9705467ca5d880048b0792",
            ),
            "ZDGardenStuff02_7": (
                "DylansGardenStuff02_7",
                "b73c096b2721faa32f2a2ead7cf59f1daaaf1ed1537834c2970106c690c6ff70",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_recording_towers.make, peer, digest)
        for name, (peer, digest) in {
            "ZDRandomFurniture02_32": (
                "DylansRandomFurniture02_32",
                "b831f8aea12da4688e949f2cbb9457b4209fe38011bf6e4d761004693919b061",
            ),
            "ZDRandomFurniture02_33": (
                "DylansRandomFurniture02_33",
                "6fada8b4f8a4c6a1f15d909d57ade04abfea5521c420c80757e84f02485aa70d",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_red_lawnmower.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_32": (
                "DylansGardenStuff01_32",
                "0ba29919db55aeaeafc45bbd0bcf894e50ed0dc9baa7cb2043115a5ee3c46e7f",
            ),
            "ZDGardenStuff01_33": (
                "DylansGardenStuff01_33",
                "1da94adefa03c6ca22da5a4227677c11e10aecfcec53de9e6e05bff759163e9d",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_safes.make, peer, digest)
        for name, (peer, digest) in {
            "ZDRandomFurniture02_24": (
                "DylansRandomFurniture02_24",
                "01553d4476de47357240fe79c14b90cf2f2f198fafa384e42834dab7ea74069d",
            ),
            "ZDRandomFurniture02_25": (
                "DylansRandomFurniture02_25",
                "c645ddb7be033ca04e7a3bad7a936c60bc585b2950a0f14ab4b2299bdf77cf83",
            ),
            "ZDRandomFurniture02_26": (
                "DylansRandomFurniture02_26",
                "93bdcf1217f1efe0de321fd7caef09db567a0e078400767ec8112243bf8a4a0c",
            ),
            "ZDRandomFurniture02_27": (
                "DylansRandomFurniture02_27",
                "dda51f55a3cada38e1b72c3e4debbed7f422c5c454c3d9fe44b64df8006ce31a",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_stacked_wooden_cases.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_18": (
                "DylansGardenStuff01_18",
                "dd9ed9a114f990c2d877754e2ac7cb34d4acd0af3dd966f4c8cb5f0bb48e95ca",
            )
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_wheelbarrows.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_2": (
                "DylansGardenStuff01_2",
                "10ff43de4a017bbc393588dd9a89b9d07d2fa52e41ea5a5db98c6ae5a2c90c2e",
            ),
            "ZDGardenStuff01_3": (
                "DylansGardenStuff01_3",
                "eb025aa8b5500d2622879508dc1520ea955b01c9e3bcd4bfb1325d4dd3bdff25",
            ),
            "ZDGardenStuff01_6": (
                "DylansGardenStuff01_6",
                "91e7af19d65374d53287b112a619219d70006ab69764bb2950bd3096217e5ebc",
            ),
            "ZDGardenStuff01_7": (
                "DylansGardenStuff01_7",
                "1f1ed2afb4e348d6125fa026db6456f8cbed4b656e2f8959da1a7965969513ba",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_wooden_containers.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_19": (
                "DylansGardenStuff01_19",
                "ae95797ef6d34d5a8095d6df2a1d3772b29f63fd37ee66925f2b810ae6ed7106",
            ),
            "ZDGardenStuff01_21": (
                "DylansGardenStuff01_21",
                "fe1c9c68f23d459eec85a5e1d9351fb81a4ae180ddb994523e576497a0673e7a",
            ),
        }.items()
    }
)
ROUTES.update(
    {
        name: (community_yellow_lawnmowers.make, peer, digest)
        for name, (peer, digest) in {
            "ZDGardenStuff01_60": (
                "DylansGardenStuff01_60",
                "27fde06c40b8bf2629984ad53e35091c7939692ff6c6c5e8c9e04cfec371dd2f",
            ),
            "ZDGardenStuff01_61": (
                "DylansGardenStuff01_61",
                "1dc0d88e9c67960d0bea546015f42c5f30f97bd70b5929bafb9b559f5a421bcc",
            ),
            "ZDGardenStuff01_62": (
                "DylansGardenStuff01_62",
                "54b89c5a6ff5f6c619d21e728dfe62f5086c57d771081bfe00179fbf1f648c04",
            ),
            "ZDGardenStuff01_63": (
                "DylansGardenStuff01_63",
                "bf04da2df3e0f2d841ddec7206dd41fd3f77c9d4da9d07dbe3f94292769458a5",
            ),
        }.items()
    }
)
