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
info = get_basic_info("19990504-35710-00001-28")
print(info)
# {
#   'BIRTHDATE': '1999-05-04',
#   'AGE': 27,
#   'GENDER': 'MALE',
#   'REGION': 'KAGERA',
#   'REGIONCODE': '35',
#   'DISTRICT': 'NGARA',
#   'DISTRICTCODE': '357',
#   'WARD': 'MURUSAGAMBA',
#   'WARDCODE': '35710',
#   'STREET': 'MURUSAGAMBA',
#   'PLACES': 'MURUSAGAMBA',
#   'LATITUDE': -2.88022,
#   'LONGITUDE': 30.84307,
#   'COORDINATE_LEVEL': 'ward',
# }

# Get full information with debug
info = get_basic_info("xxxxxxxx-xxxxx-xxxxx-xx", debug=True)
```

Other helpers:

```python
from r_nida import age, get_coordinates, LocationLookup

age("1999-05-04")                 # 27
get_coordinates("35710")          # {'LATITUDE': -2.88022, 'LONGITUDE': 30.84307, 'COORDINATE_LEVEL': 'ward'}
LocationLookup().get_ward("35710")  # every street and place in the ward, one dict each
```

### Setup Development Environment
```bash
git clone https://github.com/Henryle-hd/reverse-nida.git
cd r-nida
```
