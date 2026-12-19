data = [
    "01-01-2027 – శుక్రవారం / Friday",
    "ఆంగ్ల సంవత్సరాది / New Year’s Day",
]

dd   = data[0][0:2]    # '01'
mm   = data[0][3:5]    # '01'
yyyy = data[0][6:10]   # '2027'

day_te, day_en = [s.strip() for s in data[0][13:].split("/")]
fest_te, fest_en = [s.strip() for s in data[1].split("/")]

print({"te": day_te, "en": day_en})     # {'te': 'శుక్రవారం', 'en': 'Friday'}
print({"te": fest_te, "en": fest_en})   # {'te': 'ఆంగ్ల సంవత్సరాది', 'en': 'New Year’s Day'}
