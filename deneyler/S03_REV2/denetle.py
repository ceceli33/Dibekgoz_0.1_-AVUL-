"""S03 REV2 toplu sayımlarının iç tutarlılığı. Eğitimi tekrarlamaz."""
import json
from pathlib import Path

def main():
    arms = json.loads(Path(__file__).with_name("olcum.json").read_text("utf-8"))
    assert len(arms) == 18 and sum(x["tekrar"] for x in arms.values()) == 69
    for row in arms.values():
        assert row["D2_tam_grup"] == 0
        for key, n in [("anlam_ezber",512), ("anlam_sinav",1185), ("anlam_yeni",300)]:
            a = row[key]
            assert a["n"] == n * row["tekrar"]
            assert 0 <= a["ilk"] <= a["ilk10"] <= a["n"]
    m = arms["S03_ANA"]
    assert m["anlam_ezber"]["ilk"] == 1567
    assert m["anlam_sinav"]["ilk"] == 51 and m["anlam_sinav"]["ilk10"] == 196
    assert m["anlam_yeni"]["ilk10"] == 0
    print("18 kol, 69 eğitim. Toplamlar tutarlı.")

if __name__ == "__main__":
    main()
