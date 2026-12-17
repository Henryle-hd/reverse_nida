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
# }

# Get full information with debug
info = get_basic_info("xxxxxxxx-xxxxx-xxxxx-xx", debug=True)
```

### What it returns

| Field | Meaning |
|---|---|
| `BIRTHDATE` | Date of birth, `YYYY-MM-DD` |
| `AGE` | Age in whole years today (current year minus birth year, less one before the birthday); `None` for an invalid date |
| `GENDER` | `MALE` or `FEMALE` |
| `REGION`, `REGIONCODE` | Region and its code |
| `DISTRICT`, `DISTRICTCODE` | District and its code |
| `WARD`, `WARDCODE` | Ward and its code; empty when only the district is known |
| `STREET`, `PLACES` | The ward's first street and place |

When the ward code is unknown but its first three digits match a district, you get the region and district with the ward fields empty. When neither is known, only `BIRTHDATE`, `AGE` and `GENDER` are returned.

Other helpers:

```python
from r_nida import age, LocationLookup

age("1999-05-04")                 # 27
LocationLookup().get_ward("35710")  # every street and place in the ward, one dict each
```

### Setup Development Environment
```bash
git clone https://github.com/Henryle-hd/reverse-nida.git
cd r-nida
```
