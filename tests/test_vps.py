import pytest
import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----
def test_chargeable_weight_picks_higher():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_with_commas():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_inclusive_slabs():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_avoids_mutable_default():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert len(first) == 1
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_includes_first_line():
    res = billing.invoice_total([{"amount": 3000}, {"amount": 2500}])
    assert res == {"subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    assert billing.invoice_total([]) == {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}


def test_merge_sort_and_stability():
    data = [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1011", "Madurai")]
    res = algorithms.merge_sort(data, key=lambda r: r[1])
    assert [r[0] for r in res] == ["VPS1003", "VPS1001", "VPS1011"]


def test_find_duplicates_and_top_k():
    assert algorithms.find_duplicates(["VPS1002", "VPS1005", "VPS1002"]) == ["VPS1002"]
    parcels = [("VPS1003", 12), ("VPS1012", 18.4), ("VPS1013", 12)]
    assert algorithms.top_k_heaviest(parcels, 2) == ["VPS1012", "VPS1003"]
    assert algorithms.top_k_heaviest(parcels, 0) == []


def test_shortest_route_cases():
    g = algorithms.build_graph([("A", "B", 10), ("B", "C", 15), ("D", "E", 5)])
    assert algorithms.shortest_route(g, "A", "C") == (25, ["A", "B", "C"])
    assert algorithms.shortest_route(g, "A", "E") == (None, [])
    assert algorithms.shortest_route(g, "A", "A") == (0, ["A"])
    with pytest.raises(ValueError):
        algorithms.shortest_route(g, "Unknown", "A")


def test_parcel_validation_and_fragile_charge():
    fragile = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    assert fragile.charge() == 305
    assert isinstance(fragile, models.StandardParcel)
    with pytest.raises(ValueError):
        models.StandardParcel("VPS12", "A", "B", 5)
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", "A", "B", True)


def test_parcel_status_transitions_and_hub():
    p = models.make_parcel("VPS1001", "Shop", "Madurai", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()
    p.advance()
    p.mark_returned()
    hub = models.Hub("Trichy")
    hub.add(p)
    assert hub.total_revenue() == 0
    with pytest.raises(ValueError):
        hub.add(p)


def test_vps_export_and_errors(tmp_path, capsys):
    out_file = tmp_path / "out" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(out_file)]) == 0
    assert out_file.exists()
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert "Error: Unknown town: Trichy" in capsys.readouterr().err
