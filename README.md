# Reverse NIDA

A Python package that attempts to reverse engineer how NIDA (National Identification Authority) numbers are generated and extract basic information from National Identification Numbers (NIN) without using the official NIDA API.

## ⚠️ Disclaimer

This project is for educational and research purposes only. It attempts to understand the structure and patterns in NIDA numbers through reverse engineering. The accuracy of extracted information is not guaranteed, and this should not be used for official verification purposes.


## 🚀 Installation

### From PyPI
```bash
pip install r-nida
```

## 📖 Usage

```python
from r_nida import get_basic_info

# Analyze a NIDA number (supports both dashed and compact formats)
nin_dashed = "xxxxxxxx-xxxxx-xxxxx-xx"
nin_compact = "xxxxxxxxxxxxxxxxxxxx"

# Get basic information
info = get_basic_info("xxxxxxxx-xxxxx-xxxxx-xx")
print(info)
# {
#   'BIRTHDATE': 'xxxx-xx-xx',
#   'AGE': xx,
#   'GENDER': 'xxxx',
#   'REGION': 'xxxxxx',
#   'REGIONCODE': 'xx',
#   'DISTRICT': 'xxxxx',
#   'DISTRICTCODE': 'xxx',
#   'WARD': 'xxxxxxxxxxx',
#   'WARDCODE': 'xxxxx',
#   'STREET': 'xxxxxxxxxxx',
#   'PLACES': 'xxxxxxxxxxx',
#   'LATITUDE': -x.xxxxx,
#   'LONGITUDE': xx.xxxxx,
#   'COORDINATE_LEVEL': 'xxxx',
#   'CONSTITUENCY': 'xxxxxx',
#   'WARD_POPULATION': xxxxx,
#   'WARD_MALE': xxxxx,
#   'WARD_FEMALE': xxxxx,
#   'WARD_HOUSEHOLDS': xxxxx,
# }

# Get full information with debug
info = get_basic_info("xxxxxxxx-xxxxx-xxxxx-xx", debug=True)
```

Credit: ward coordinates from NBS / UN OCHA ([HDX](https://data.humdata.org/dataset/cod-ab-tza), CC BY-IGO).

Credit: constituencies and ward population from the [NBS 2022 census](https://sensa.nbs.go.tz/publication/majimbo3a.pdf).

Credit: Zanzibar postcodes from [mojasky.com](https://mojasky.com/postal-zip-codes-za-mikoa-yote-tanzania/) (unofficial, 2020).

### Setup Development Environment
```bash
git clone https://github.com/Henryle-hd/reverse-nida.git
cd r-nida
```
