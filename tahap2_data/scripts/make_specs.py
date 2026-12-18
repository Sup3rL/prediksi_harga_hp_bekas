"""Membuat specs_lookup.csv: spesifikasi resmi per model (diisi dari spesifikasi pabrikan).

PERLU DICEK MANUAL (spot-check) terhadap situs resmi / GSMArena sebelum dipakai di laporan.
Kolom kosong = belum diketahui pasti (dibiarkan NaN, tidak ditebak).
Model rilis 2026 hanya diisi tahun (spesifikasi belum diverifikasi).
"""
import csv
import re
from pathlib import Path

# model, tahun, bulan, layar_inch, kamera_mp, baterai_mah, prosesor, ram_default_gb (hanya jika 1 varian)
S = """
iPhone 7|2016|9|4.7|12|1960|Apple A10 Fusion|2
iPhone 7 Plus|2016|9|5.5|12|2900|Apple A10 Fusion|3
iPhone 8|2017|9|4.7|12|1821|Apple A11 Bionic|2
iPhone 8 Plus|2017|9|5.5|12|2691|Apple A11 Bionic|3
iPhone X|2017|11|5.8|12|2716|Apple A11 Bionic|3
iPhone XR|2018|10|6.1|12|2942|Apple A12 Bionic|3
iPhone XS|2018|9|5.8|12|2658|Apple A12 Bionic|4
iPhone XS Max|2018|9|6.5|12|3174|Apple A12 Bionic|4
iPhone 11|2019|9|6.1|12|3110|Apple A13 Bionic|4
iPhone 11 Pro|2019|9|5.8|12|3046|Apple A13 Bionic|4
iPhone 11 Pro Max|2019|9|6.5|12|3969|Apple A13 Bionic|4
iPhone SE|2022|3|4.7|12|2018|Apple A15 Bionic|4
iPhone 12 Mini|2020|11|5.4|12|2227|Apple A14 Bionic|4
iPhone 12|2020|10|6.1|12|2815|Apple A14 Bionic|4
iPhone 12 Pro|2020|10|6.1|12|2815|Apple A14 Bionic|6
iPhone 12 Pro Max|2020|11|6.7|12|3687|Apple A14 Bionic|6
iPhone 13 Mini|2021|9|5.4|12|2438|Apple A15 Bionic|4
iPhone 13|2021|9|6.1|12|3240|Apple A15 Bionic|4
iPhone 13 Pro|2021|9|6.1|12|3095|Apple A15 Bionic|6
iPhone 13 Pro Max|2021|9|6.7|12|4352|Apple A15 Bionic|6
iPhone 14|2022|9|6.1|12|3279|Apple A15 Bionic|6
iPhone 14 Plus|2022|10|6.7|12|4325|Apple A15 Bionic|6
iPhone 14 Pro|2022|9|6.1|48|3200|Apple A16 Bionic|6
iPhone 14 Pro Max|2022|9|6.7|48|4323|Apple A16 Bionic|6
iPhone 15|2023|9|6.1|48|3349|Apple A16 Bionic|6
iPhone 15 Plus|2023|9|6.7|48|4383|Apple A16 Bionic|6
iPhone 15 Pro|2023|9|6.1|48|3274|Apple A17 Pro|8
iPhone 15 Pro Max|2023|9|6.7|48|4422|Apple A17 Pro|8
iPhone 16|2024|9|6.1|48|3561|Apple A18|8
iPhone 16 Plus|2024|9|6.7|48|4674|Apple A18|8
iPhone 16 Pro|2024|9|6.3|48|3582|Apple A18 Pro|8
iPhone 16 Pro Max|2024|9|6.9|48|4685|Apple A18 Pro|8
iPhone 16 E|2025|2|6.1|48|4005|Apple A18|8
iPhone 17|2025|9|6.3|48||Apple A19|8
iPhone 17 Pro|2025|9|6.3|48||Apple A19 Pro|12
iPhone 17 Pro Max|2025|9|6.9|48||Apple A19 Pro|12
Galaxy S10|2019|3|6.1|12|3400|Exynos 9820|8
Galaxy S10+|2019|3|6.4|12|4100|Exynos 9820|8
Galaxy S20|2020|3|6.2|12|4000|Exynos 990|8
Galaxy S20+|2020|3|6.7|12|4500|Exynos 990|8
Galaxy S20 Ultra|2020|3|6.9|108|5000|Exynos 990|12
Galaxy S20 FE|2020|10|6.5|12|4500|Exynos 990|
Galaxy S21|2021|1|6.2|12|4000|Exynos 2100|8
Galaxy S21+|2021|1|6.7|12|4800|Exynos 2100|8
Galaxy S21 Ultra|2021|1|6.8|108|5000|Exynos 2100|
Galaxy S21 FE|2022|1|6.4|12|4500|Snapdragon 888|8
Galaxy S22|2022|2|6.1|50|3700|Snapdragon 8 Gen 1|8
Galaxy S22+|2022|2|6.6|50|4500|Snapdragon 8 Gen 1|8
Galaxy S22 Ultra|2022|2|6.8|108|5000|Snapdragon 8 Gen 1|
Galaxy S23|2023|2|6.1|50|3900|Snapdragon 8 Gen 2|8
Galaxy S23+|2023|2|6.6|50|4700|Snapdragon 8 Gen 2|8
Galaxy S23 Ultra|2023|2|6.8|200|5000|Snapdragon 8 Gen 2|
Galaxy S23 FE|2023|10|6.4|50|4500|Exynos 2200|8
Galaxy S24|2024|1|6.2|50|4000|Exynos 2400|8
Galaxy S24+|2024|1|6.7|50|4900|Exynos 2400|12
Galaxy S24 Ultra|2024|1|6.8|200|5000|Snapdragon 8 Gen 3|12
Galaxy S24 FE|2024|10|6.7|50|4700|Exynos 2400e|8
Galaxy S25|2025|2|6.2|50|4000|Snapdragon 8 Elite|12
Galaxy S25+|2025|2|6.7|50|4900|Snapdragon 8 Elite|12
Galaxy S25 Ultra|2025|2|6.9|200|5000|Snapdragon 8 Elite|12
Galaxy S25 FE|2025|9|6.7|50|4900|Exynos 2400|8
Galaxy S26|2026|3|||||
Galaxy S26+|2026|3|||||
Galaxy S26 Ultra|2026|3|||||
Galaxy S8|2017|4|5.8|12|3000|Exynos 8895|4
Galaxy S8+|2017|4|6.2|12|3500|Exynos 8895|4
Galaxy S9|2018|3|5.8|12|3000|Exynos 9810|4
Galaxy S9+|2018|3|6.2|12|3500|Exynos 9810|6
Galaxy Note 8|2017|9|6.3|12|3300|Exynos 8895|6
Galaxy Note 9|2018|8|6.4|12|4000|Exynos 9810|
Galaxy S25 Edge|2025|5|6.7|200|3900|Snapdragon 8 Elite|12
Galaxy A7|2018|10|6.0|24|3300|Exynos 7885|
Galaxy A30s|2019|9|6.4|25|4000|Exynos 7904|
Galaxy A31|2020|4|6.4|48|5000|Helio P65|
Galaxy A01|2020|1|5.7|13|3000|Snapdragon 439|2
Galaxy A07|2025|8|||||
Galaxy A17|2025|8|||||
Galaxy A37|2026|3|||||
Galaxy A57|2026|3|||||
iPhone 6|2014|9|4.7|8|1810|Apple A8|1
Galaxy A10|2019|3|6.2|13|3400|Exynos 7884|2
Galaxy A6+|2018|5|6.0|16|3500|Snapdragon 450|
Galaxy Note 5|2015|8|5.7|16|3000|Exynos 7420|4
Redmi 7|2019|3|6.26|12|4000|Snapdragon 632|
Redmi 8|2019|10|6.22|12|5000|Snapdragon 439|
Redmi 8A Pro|2020|4|6.22|13|5000|Snapdragon 439|
Redmi 5|2017|12|5.7|12|3300|Snapdragon 450|
Redmi 5A|2017|10|5.0|13|3000|Snapdragon 425|2
Redmi A2|2023|3|6.52|8|5000|Helio G36|
Redmi Note 5|2018|3|5.99|12|4000|Snapdragon 636|
Redmi Note 5 Pro|2018|2|5.99|12|4000|Snapdragon 636|
Redmi Note 7|2019|1|6.3|48|4000|Snapdragon 660|
Xiaomi 10|2020|2|6.67|108|4780|Snapdragon 865|8
Xiaomi 10T Pro|2020|9|6.67|108|5000|Snapdragon 865|8
Xiaomi 11 Lite|2021|3|6.55|64|4250|Snapdragon 732G|
Xiaomi 12 Pro|2022|3|6.73|50|4600|Snapdragon 8 Gen 1|
Xiaomi 12 Lite|2022|7|6.55|108|4300|Snapdragon 778G|
Xiaomi 13|2023|2|6.36|50|4500|Snapdragon 8 Gen 2|
Xiaomi 14 Ultra|2024|2|6.73|50|5000|Snapdragon 8 Gen 3|16
Xiaomi 15|2024|10|6.36|50|5240|Snapdragon 8 Elite|12
POCO M4 Pro|2022|3|6.43|64|5000|Helio G96|
POCO F2 Pro|2020|5|6.67|64|4700|Snapdragon 865|
POCO C75|2024|10|6.88|50|5160|Helio G81-Ultra|
Oppo A5 2020|2019|9|6.5|12|5000|Snapdragon 665|
Oppo A9 2020|2019|9|6.5|48|5000|Snapdragon 665|
Oppo A12|2020|4|6.22|13|4230|Helio P35|
Oppo A17K|2022|10|6.56|8|5000|Helio G35|3
Oppo A31|2020|2|6.5|12|4230|Helio P35|
Oppo A37F|2016|6|5.0|8|2630|Snapdragon 410|2
Oppo A37|2016|6|5.0|8|2630|Snapdragon 410|2
Oppo A71|2017|9|5.2|13|3000|MediaTek MT6750|
Oppo A76|2022|2|6.56|13|5000|Snapdragon 680|
Oppo A79|2023|10|6.72|50|5000|Dimensity 6020|8
Oppo A83|2018|1|5.7|13|3180|Helio P23|
Oppo A92|2020|5|6.5|48|5000|Snapdragon 665|8
Oppo Reno2|2019|9|6.5|48|4000|Snapdragon 730G|8
Oppo Reno7 Z|2022|4|6.43|64|4500|Snapdragon 695|8
Oppo Reno12 Pro|2024|6|6.7|50|5000|Dimensity 7300-Energy|12
Vivo V5|2016|11|5.5|13|3000|MediaTek MT6750|4
Vivo V9|2018|4|6.3|16|3260|Snapdragon 626|4
Vivo V15|2019|3|6.53|12|4000|Helio P70|6
Vivo V17|2019|12|6.44|48|4500|Snapdragon 675|8
Vivo V17 Pro|2019|9|6.44|48|4100|Snapdragon 675|8
Vivo V20SE|2020|10|6.44|48|4100|Snapdragon 665|8
Vivo V23|2022|1|6.44|64|4200|Dimensity 920|
Vivo V29E|2023|8|6.78|64|4800|Snapdragon 695|8
Vivo V50|2025|2|6.77|50|6000|Snapdragon 7 Gen 3|
Vivo X50|2020|6|6.56|48|4200|Snapdragon 730|8
Vivo X80 Pro|2022|4|6.78|50|4700|Snapdragon 8 Gen 1|12
Vivo X100|2023|11|6.78|50|5000|Dimensity 9300|
Vivo T1|2022|2|6.58|50|5000|Snapdragon 695|
Vivo Y12I|2020|6|6.35|13|5000|Snapdragon 439|3
Vivo Y15|2019|5|6.35|13|5000|Helio P35|4
Vivo Y20S|2020|10|6.51|13|5000|Helio P35|
Vivo Y21A|2021|11|6.51|13|5000|Helio P35|
Vivo Y21S|2021|9|6.51|50|5000|Helio G80|4
Vivo Y27S|2023|9|6.64|50|5000|Snapdragon 680|8
Vivo Y30|2020|5|6.47|13|5000|Helio P35|4
Vivo Y30I|2020|10|6.47|13|5000|Helio P35|
Vivo Y33T|2022|1|6.58|50|5000|Snapdragon 680|8
Vivo Y35|2022|8|6.58|50|5000|Snapdragon 680|8
Vivo Y51|2020|12|6.58|48|5000|Snapdragon 662|8
Vivo Y53S|2021|7|6.58|64|5000|Helio G80|8
Vivo Y71|2018|4|5.99|13|3360|Snapdragon 425|
Vivo Y72|2021|3|6.58|48|5000|Dimensity 700|8
Oppo Reno15 F|2026|1|6.57|50|7000|Snapdragon 6 Gen 1|
Oppo Reno15|2026|1|6.59|50|6500|Snapdragon 7 Gen 4|
Oppo Reno16 F|2026|6|6.57|||Dimensity 7300-Energy|
Oppo Reno16|2026|7|6.32|50|||
Oppo Reno14 F|2025|7|6.57|50|6000|Snapdragon 6 Gen 1|
Oppo A5|2025|5|6.67|50|6000|Snapdragon 6s 4G Gen 1|
Oppo A3X|2024|8|6.67|8|5100|Snapdragon 6s 4G Gen 1|
Oppo A5I|2024|8|6.67|8|5100|Snapdragon 6s 4G Gen 1|
Oppo A6|2026|1|6.75|50|7000|Snapdragon 685|
Oppo A6T|2026|1|6.75||6500|Snapdragon 685|
Oppo A6S|2026|1|6.75|50|7000|Dimensity 6300|
Oppo A6X|2025|12|6.75||6500|Snapdragon 685|
Oppo A6C|2026|1|6.75||6500|Snapdragon 685|
Oppo Find X9|2025|10|6.59|50|7025|Dimensity 9500|
Oppo Find X9 Pro|2025|10|6.78|50|7500|Dimensity 9500|
Vivo V70|2026|2|6.59|50|6500|Snapdragon 7 Gen 4|
Vivo V80|2026|10|6.59|50|7200|Snapdragon 7 Gen 4|
Vivo V60|2025|8|6.77|50|6500|Snapdragon 7 Gen 4|
Vivo V60 Lite|2025|9|6.77|50|6500||
Vivo V50 Lite|2025|3|6.77|50|6500|Snapdragon 685|8
Vivo V40 Lite|2024|9|||||
Vivo X300|2025|10|6.31|200|6040|Dimensity 9500|
Vivo X300 Pro|2025|10|6.78|50|6510|Dimensity 9500|
Vivo Y28|2024|6|6.68|50|6000|Helio G85|
Vivo Y29|2025|3|6.68|50|||
Vivo Y21D|2025|9|6.68|50|6500|Unisoc T7225|
Vivo Y31D Pro|2026|1|6.75|50|||
Vivo Y11D|2026|3|6.74|50|6500|Unisoc T7225|4
Vivo Y05|2026|2|6.74|8|6500|Unisoc T7225|4
Vivo Y04S|2025|8|6.74|13|||
Vivo Y400|2025|7|6.67||6000|Snapdragon 685|
Vivo Y500|2026|6|6.83||8100||
Vivo Y18|2024|5|6.56|50|5000|Helio G85|
Redmi 17|2026|8|6.9|50||Snapdragon 4 Gen 5|
Redmi 15|2025|8|6.9|50|7000||
Redmi 15C|2025|8|6.9|50|6000|Helio G81-Ultra|
Redmi A7 Pro|2026|4|6.9|13|6000|Unisoc T7250|4
Redmi Note 15|2025|12|6.77|108|6000|Helio G100-Ultra|
Redmi Note 15 Pro|2026|1|6.77|200|6500|Helio G200-Ultra|
Redmi Note 17|2026|8|6.99|50|||
Xiaomi 17|2026|2|6.3|50|6330|Snapdragon 8 Elite Gen 5|12
Xiaomi 17 Ultra|2026|2|6.9|50|6000|Snapdragon 8 Elite Gen 5|
Xiaomi 17T|2026|5|6.59|50||Dimensity 8500-Ultra|
Xiaomi 17T Pro|2026|5|6.83|50|7000|Dimensity 9500|
POCO F8 Ultra|2025|11|6.9|50|6500|Snapdragon 8 Elite Gen 5|
POCO X8 Pro|2026|3|6.59|50|6500|Dimensity 8500-Ultra|
iPhone Air|2025|9|6.5|48||Apple A19 Pro|12
Oppo F5|2017|11|6.0|16|3200|Helio P23|
Oppo F7|2018|4|6.23|16|3400|Helio P60|
Oppo F9|2018|8|6.3|16|3500|Helio P60|
Oppo F11|2019|3|6.53|48|4020|Helio P70|
Oppo F11 Pro|2019|3|6.53|48|4000|Helio P70|
POCO F7|2025|6|6.83|50|6500|Snapdragon 8s Gen 4|
POCO C71|2025|4|6.88|32|5200|Unisoc T7250|
Oppo F3 Plus|2017|3|6.0|16|4000|Snapdragon 653|4
Oppo F9 Pro|2018|8|6.3|16|3500|Helio P60|6
Galaxy Note 10|2019|8|6.3|12|3500|Exynos 9825|8
Galaxy Note 10+|2019|8|6.8|12|4300|Exynos 9825|12
Galaxy Note 20|2020|8|6.7|12|4300|Exynos 990|8
Galaxy Note 20 Ultra|2020|8|6.9|108|4500|Exynos 990|8
Galaxy Z Fold3|2021|8|7.6|12|4400|Snapdragon 888|12
Galaxy Z Fold4|2022|8|7.6|50|4400|Snapdragon 8+ Gen 1|12
Galaxy Z Fold5|2023|8|7.6|50|4400|Snapdragon 8 Gen 2|12
Galaxy Z Fold6|2024|7|7.6|50|4400|Snapdragon 8 Gen 3|12
Galaxy Z Fold7|2025|7|8.0|200|4400|Snapdragon 8 Elite|12
Galaxy Z Fold8|2026|7|||||
Galaxy Z Flip3|2021|8|6.7|12|3300|Snapdragon 888|8
Galaxy Z Flip4|2022|8|6.7|12|3700|Snapdragon 8+ Gen 1|8
Galaxy Z Flip5|2023|8|6.7|12|3700|Snapdragon 8 Gen 2|8
Galaxy Z Flip6|2024|7|6.7|50|4000|Snapdragon 8 Gen 3|12
Galaxy Z Flip7|2025|7|6.9|50|4300|Exynos 2500|12
Galaxy Z Flip8|2026|7|||||
Galaxy A03|2021|12|6.5|48|5000|Unisoc T606|
Galaxy A03s|2021|8|6.5|13|5000|Helio P35|
Galaxy A04|2022|10|6.5|50|5000|Helio P35|
Galaxy A04s|2022|9|6.5|50|5000|Exynos 850|
Galaxy A05|2023|10|6.7|50|5000|Helio G85|
Galaxy A05s|2023|10|6.7|50|5000|Snapdragon 680|
Galaxy A06|2024|8|6.7|50|5000|Helio G85|
Galaxy A10s|2019|8|6.2|13|4000|Helio P22|2
Galaxy A11|2020|3|6.4|13|4000|Snapdragon 450|
Galaxy A12|2020|12|6.5|48|5000|Helio P35|
Galaxy A13|2022|3|6.6|50|5000|Exynos 850|
Galaxy A14|2023|1|6.6|50|5000|Helio G80|
Galaxy A15|2023|12|6.5|50|5000|Helio G99|
Galaxy A16|2024|10|6.7|50|5000|Helio G99|
Galaxy A21s|2020|6|6.5|48|5000|Exynos 850|
Galaxy A22|2021|7|6.4|48|5000|Helio G80|
Galaxy A23|2022|3|6.6|50|5000|Snapdragon 680|
Galaxy A24|2023|5|6.5|50|5000|Helio G99|
Galaxy A25|2023|12|6.5|50|5000|Exynos 1280|
Galaxy A26|2025|3|6.7|50|5000|Exynos 1380|
Galaxy A32|2021|2|6.4|64|5000|Helio G80|
Galaxy A33|2022|3|6.4|48|5000|Exynos 1280|
Galaxy A34|2023|3|6.6|48|5000|Dimensity 1080|
Galaxy A35|2024|3|6.6|50|5000|Exynos 1380|
Galaxy A36|2025|3|6.7|50|5000|Snapdragon 6 Gen 3|
Galaxy A50|2019|3|6.4|25|4000|Exynos 9610|
Galaxy A50s|2019|9|6.4|48|4000|Exynos 9611|
Galaxy A51|2019|12|6.5|48|4000|Exynos 9611|
Galaxy A52|2021|3|6.5|64|4500|Snapdragon 720G|8
Galaxy A52s|2021|9|6.5|64|4500|Snapdragon 778G|8
Galaxy A53|2022|3|6.5|64|5000|Exynos 1280|8
Galaxy A54|2023|3|6.4|50|5000|Exynos 1380|8
Galaxy A55|2024|3|6.6|50|5000|Exynos 1480|
Galaxy A56|2025|3|6.7|50|5000|Exynos 1580|
Galaxy A71|2020|1|6.7|64|4500|Snapdragon 730|8
Galaxy A73|2022|4|6.7|108|5000|Snapdragon 778G|8
Redmi Note 8|2019|8|6.3|48|4000|Snapdragon 665|
Redmi Note 8 Pro|2019|8|6.53|64|4500|Helio G90T|
Redmi Note 9|2020|4|6.53|48|5020|Helio G85|
Redmi Note 9 Pro|2020|3|6.67|64|5020|Snapdragon 720G|
Redmi Note 10|2021|3|6.43|48|5000|Snapdragon 678|
Redmi Note 10 Pro|2021|3|6.67|108|5020|Snapdragon 732G|
Redmi Note 10S|2021|4|6.43|64|5000|Helio G95|
Redmi Note 11|2022|1|6.43|50|5000|Snapdragon 680|
Redmi Note 11 Pro|2022|2|6.67|108|5000|Helio G96|
Redmi Note 12|2023|3|6.67|50|5000|Snapdragon 685|
Redmi Note 12 Pro|2023|1|6.67|50|5000|Dimensity 1080|
Redmi Note 13|2024|1|6.67|108|5000|Snapdragon 685|
Redmi Note 13 Pro|2024|1|6.67|200|5000|Helio G99-Ultra|
Redmi Note 13 Pro+|2024|1|6.67|200|5000|Dimensity 7200-Ultra|
Redmi Note 14|2025|1|6.67|108|5500|Helio G99-Ultra|
Redmi Note 14 Pro|2025|1|6.67|200|5500|Helio G100-Ultra|
Redmi Note 14 Pro+|2025|1|6.67|200|5110|Snapdragon 7s Gen 3|
Redmi 9|2020|6|6.53|13|5020|Helio G80|
Redmi 9A|2020|7|6.53|13|5000|Helio G25|2
Redmi 9C|2020|7|6.53|13|5000|Helio G35|
Redmi 9T|2021|1|6.53|48|6000|Snapdragon 662|
Redmi 10|2021|8|6.5|50|5000|Helio G88|
Redmi 10A|2022|3|6.53|13|5000|Helio G25|
Redmi 10C|2022|3|6.71|50|5000|Snapdragon 680|
Redmi 12|2023|6|6.79|50|5000|Helio G88|
Redmi 12C|2023|1|6.71|50|5000|Helio G85|
Redmi 13|2024|6|6.79|108|5030|Helio G91-Ultra|
Redmi 13C|2023|11|6.74|50|5000|Helio G85|
Redmi 14C|2024|8|6.88|50|5160|Helio G81-Ultra|
Redmi A3|2024|2|6.71|8|5000|Helio G36|
Redmi A5|2025|3|6.88|32|5200|Unisoc T7250|
POCO X3|2020|9|6.67|64|5160|Snapdragon 732G|
POCO X3 Pro|2021|3|6.67|48|5160|Snapdragon 860|
POCO X4 Pro|2022|3|6.67|108|5000|Snapdragon 695|
POCO X5|2023|2|6.67|48|5000|Snapdragon 695|
POCO X5 Pro|2023|2|6.67|108|5000|Snapdragon 778G|
POCO X6|2024|1|6.67|64|5100|Snapdragon 7s Gen 2|
POCO X6 Pro|2024|1|6.67|64|5000|Dimensity 8300-Ultra|
POCO X7|2025|1|6.67|50|5500|Dimensity 7300-Ultra|
POCO X7 Pro|2025|1|6.67|50|6000|Dimensity 8400-Ultra|
POCO F3|2021|3|6.67|48|4520|Snapdragon 870|
POCO F4|2022|6|6.67|64|4500|Snapdragon 870|
POCO F5|2023|5|6.67|64|5000|Snapdragon 7+ Gen 2|
POCO F6|2024|5|6.67|50|5000|Snapdragon 8s Gen 3|
POCO M3|2020|11|6.53|48|6000|Snapdragon 662|
POCO M5|2022|9|6.58|50|5000|Helio G99|
POCO M6 Pro|2024|4|6.67|64|5000|Helio G99-Ultra|
POCO C40|2022|6|6.71|13|6000|JLQ JR510|
POCO C65|2023|11|6.74|50|5000|Helio G85|
Xiaomi 11T|2021|9|6.67|108|5000|Dimensity 1200|8
Xiaomi 11T Pro|2021|9|6.67|108|5000|Snapdragon 888|
Xiaomi 12|2022|3|6.28|50|4500|Snapdragon 8 Gen 1|
Xiaomi 12T|2022|10|6.67|108|5000|Dimensity 8100-Ultra|8
Xiaomi 13T|2023|9|6.67|50|5000|Dimensity 8200-Ultra|
Xiaomi 13T Pro|2023|9|6.67|50|5000|Dimensity 9200+|12
Xiaomi 14|2024|2|6.36|50|4610|Snapdragon 8 Gen 3|12
Xiaomi 14T|2024|9|6.67|50|5000|Dimensity 8300-Ultra|12
Xiaomi 14T Pro|2024|9|6.67|50|5000|Dimensity 9300+|12
Xiaomi 15T|2025|9|||||
Xiaomi 15T Pro|2025|9|||||
Oppo A3S|2018|7|6.2|13|4230|Snapdragon 450|
Oppo A5S|2019|3|6.2|13|4230|Helio P35|
Oppo A9|2019|9|6.5|48|5000|Snapdragon 665|
Oppo A15|2020|10|6.52|13|4230|Helio P35|
Oppo A16|2021|7|6.52|13|5000|Helio G35|
Oppo A17|2022|9|6.56|50|5000|Helio G35|4
Oppo A18|2023|12|6.56|8|5000|Helio G85|4
Oppo A38|2023|9|6.56|50|5000|Helio G85|
Oppo A53|2020|9|6.5|13|5000|Snapdragon 460|
Oppo A54|2021|4|6.51|13|5000|Helio P35|
Oppo A57|2022|6|6.56|13|5000|Helio G35|
Oppo A58|2023|8|6.72|50|5000|Helio G85|
Oppo A60|2024|8|6.67|50|5100|Snapdragon 680|
Oppo A74|2021|4|6.43|48|5000|Snapdragon 662|
Oppo A77S|2022|9|6.56|50|5000|Snapdragon 680|8
Oppo A78|2023|7|6.43|50|5000|Snapdragon 680|8
Oppo A95|2021|11|6.43|48|5000|Snapdragon 662|8
Oppo A96|2022|1|6.59|50|5000|Snapdragon 680|8
Oppo A98|2023|5|6.72|64|5000|Snapdragon 695|8
Oppo Reno4|2020|8|6.4|48|4015|Snapdragon 720G|8
Oppo Reno4 F|2020|10|6.43|48|4000|Helio P95|8
Oppo Reno5|2021|1|6.43|64|4310|Snapdragon 720G|8
Oppo Reno5 F|2021|3|6.43|48|4310|Helio P95|8
Oppo Reno6|2021|7|6.43|64|4310|Snapdragon 720G|8
Oppo Reno7|2022|1|6.43|64|4500|Snapdragon 680|8
Oppo Reno8|2022|8|6.43|50|4500|Snapdragon 680|8
Oppo Reno8 T|2023|2|6.43|100|5000|Helio G99|8
Oppo Reno10|2023|7|6.7|64|5000|Dimensity 7050|8
Oppo Reno10 Pro|2023|7|6.7|50|4600|Snapdragon 778G|12
Oppo Reno11|2024|1|6.7|50|5000|Dimensity 7050|
Oppo Reno11 F|2024|2|6.7|64|5000|Dimensity 7050|8
Oppo Reno12|2024|6|6.7|50|5000|Dimensity 7300-Energy|
Oppo Reno12 F|2024|6|6.67|50|5000||
Oppo Reno13|2025|1|6.59|50|5600|Dimensity 8350|
Oppo Reno13 F|2025|2|6.67|50|5800|Helio G100|
Oppo Reno14|2025|7|||||
Oppo Find X5 Pro|2022|3|6.7|50|5000|Snapdragon 8 Gen 1|12
Oppo Find X8|2024|11|6.59|50|5630|Dimensity 9400|
Oppo Find X8 Pro|2024|11|6.78|50|5910|Dimensity 9400|
Vivo Y02|2022|12|6.51|8|5000|Helio P22|
Vivo Y03|2023|12|6.56|13|5000|Helio G85|
Vivo Y12|2019|5|6.35|13|5000|Helio P22|
Vivo Y12S|2020|12|6.51|13|5000|Helio P35|3
Vivo Y15S|2021|10|6.51|13|5000|Helio P35|3
Vivo Y16|2022|9|6.51|13|5000|Helio P35|
Vivo Y17|2019|4|6.35|13|5000|Helio P35|4
Vivo Y17S|2023|9|6.56|50|5000|Helio G85|
Vivo Y19|2019|11|6.53|16|5000|Helio P65|
Vivo Y19S|2024|10|6.68|50|5500|Unisoc T612|
Vivo Y20|2020|9|6.51|13|5000|Snapdragon 460|
Vivo Y21|2021|8|6.51|13|5000|Helio P35|
Vivo Y22|2022|9|6.55|50|5000|Helio G85|
Vivo Y27|2023|7|6.64|50|5000|Helio G85|
Vivo Y36|2023|6|6.64|50|5000|Snapdragon 680|8
Vivo Y91C|2019|3|6.22|13|4030|Helio P22|2
Vivo V20|2020|10|6.44|64|4000|Snapdragon 720G|8
Vivo V21|2021|4|6.44|64|4000||8
Vivo V23E|2021|11|6.44|64|4050|Helio G96|8
Vivo V25|2022|9|6.44|64|4500|Dimensity 900|8
Vivo V25E|2022|8|6.44|64|4500|Helio G99|8
Vivo V27|2023|4|6.78|50|4600|Dimensity 7200|
Vivo V27E|2023|4|6.62|64|4600|Helio G99|8
Vivo V29|2023|10|6.78|50|4600|Snapdragon 778G|
Vivo V30|2024|3|6.78|50|5000|Snapdragon 7 Gen 3|
Vivo V30E|2024|5|6.78|50|5500|Snapdragon 6 Gen 1|
Vivo V40|2024|8|6.78|50|5500|Snapdragon 7 Gen 3|
Vivo X60 Pro|2021|3|6.56|48|4200|Snapdragon 870|12
Vivo X80|2022|5|6.78|50|4500|Dimensity 9000|12
Vivo X100 Pro|2024|1|6.78|50|5400|Dimensity 9300|
Vivo X200|2024|10|6.67|50|5800|Dimensity 9400|
Vivo X200 Pro|2024|10|6.78|50|6000|Dimensity 9400|
"""

TIERS = [
    ("Flagship", r"^Apple|Exynos 8895|Snapdragon 8|Snapdragon 8[6-8]\d|Exynos (9[89]\d\d|990|2[1-5]\d\d)|Dimensity 9\d\d\d|Dimensity 9\d\d\d\+"),
    ("Upper-Mid", r"Snapdragon 7\+? ?Gen|Snapdragon 7s|Snapdragon 77\d|Snapdragon 860|Dimensity (8\d\d\d|1[12]00|7200|7300)|Exynos (1480|1580)"),
    ("Mid", r"Snapdragon (6|7[0-6]\d)|Helio (G9\d|G100|G200|P9\d|G90T)|Exynos (1280|1330|1380|96\d\d)|Dimensity (1080|9[02]0|700|7050|6\d\d\d)"),
    ("Entry", r"Helio|Snapdragon 4|Unisoc|JLQ|Exynos 850|Exynos 7"),
]


def tier(chip: str) -> str:
    for name, pat in TIERS:
        if chip and re.search(pat, chip):
            return name
    return ""


out = Path(__file__).resolve().parent.parent / "data" / "3_final" / "specs_lookup.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["model", "tahun_rilis", "bulan_rilis", "layar_inch", "kamera_mp", "baterai_mah",
                "prosesor", "prosesor_tier", "ram_default_gb", "merek_spek"])
    n = 0
    for line in S.strip().splitlines():
        m, th, bl, ly, km, bt, chip, ram = [x.strip() for x in (line.split("|") + [""] * 8)[:8]]
        merek = ("Apple" if m.startswith("iPhone") else "Samsung" if m.startswith("Galaxy") else
                 "Xiaomi" if m.split()[0] in ("Redmi", "POCO", "Xiaomi") else m.split()[0])
        w.writerow([m, th, bl, ly, km, bt, chip, tier(chip), ram, merek])
        n += 1
print(f"{n} model -> {out}")
