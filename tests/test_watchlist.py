from app.models.notification import Notification
from app.models.watchlist import Watchlist
from app.services.price_service import upsert_shop_price
from tests.conftest import login_as


def test_watchlist_and_price_drop_notification(client, sample_world):
    cust1 = sample_world["cust1"]
    owner = sample_world["owner"]
    shop_a = sample_world["shop_a"]
    var_1kg = sample_world["var_1kg"]

    upsert_shop_price(shop_a.id, var_1kg.id, 68.0, owner.id)

    login_as(client, "cust1@test.local")
    res = client.post(
        "/watchlist/add",
        data={
            "variant_id": var_1kg.id,
            "target_price": "63.00",
            "notify_on_drop": "on",
            "notes": "Weekly rice",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert Watchlist.query.filter_by(user_id=cust1.id, variant_id=var_1kg.id).count() == 1

    # Owner lowers price below target -> triggers notification
    upsert_shop_price(shop_a.id, var_1kg.id, 60.0, owner.id)
    notes = Notification.query.filter_by(user_id=cust1.id, notification_type="price_drop").all()
    assert len(notes) >= 1



def test_quick_toggle_and_remove_watchlist_item(client, sample_world):
    cust = sample_world["cust2"]
    var_1kg = sample_world["var_1kg"]
    login_as(client, "cust2@test.local")

    res_on = client.post(f"/watchlist/quick-toggle/{var_1kg.id}", follow_redirects=True)
    assert res_on.status_code == 200
    wl = Watchlist.query.filter_by(user_id=cust.id, variant_id=var_1kg.id).first()
    assert wl is not None

    rem = client.post(f"/watchlist/{wl.id}/remove", follow_redirects=True)
    assert rem.status_code == 200
    assert Watchlist.query.filter_by(user_id=cust.id, variant_id=var_1kg.id).count() == 0



def test_price_increase_does_not_trigger_drop_alert(sample_world):
    cust = sample_world["cust1"]
    owner = sample_world["owner"]
    shop_a = sample_world["shop_a"]
    var_1kg = sample_world["var_1kg"]

    from app.services.watchlist_service import add_or_update_watchlist

    upsert_shop_price(shop_a.id, var_1kg.id, 55.0, owner.id)
    add_or_update_watchlist(cust.id, var_1kg.id, target_price=60.0)
    before = Notification.query.filter_by(user_id=cust.id, notification_type="price_drop").count()
    upsert_shop_price(shop_a.id, var_1kg.id, 62.0, owner.id)
    after = Notification.query.filter_by(user_id=cust.id, notification_type="price_drop").count()
    assert after == before
