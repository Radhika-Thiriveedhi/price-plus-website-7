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
