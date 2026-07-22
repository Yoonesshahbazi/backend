"""
Multi-store cart optimizer (Snap Market style).
"""
from collections import defaultdict
from apps.marketplace.models import Offer
from apps.catalog.models import Game
from apps.marketplace.models import Store, Capacity


def optimize_cart(items):
    """
    items: [{gameId, capacity}, ...]
    """
    normalized = []
    seen = set()
    for raw in items:
        game_id = raw.get('gameId') or raw.get('game_id')
        capacity = int(raw.get('capacity') or 3)
        key = f'{game_id}:{capacity}'
        if not game_id or key in seen:
            continue
        seen.add(key)
        normalized.append({'game_id': game_id, 'capacity': capacity, 'key': key})

    if not normalized:
        return {
            'plans': [],
            'recommended': None,
            'uncovered': [],
            'message': 'سبد خالی است',
        }

    coverable = []
    uncovered = []
    for item in normalized:
        offers = list(
            Offer.objects.filter(
                game_id=item['game_id'],
                capacity_id=item['capacity'],
                in_stock=True,
            )
            .select_related('store', 'game', 'capacity')
            .order_by('price')
        )
        game = Game.objects.filter(id=item['game_id']).first()
        capacity = Capacity.objects.filter(id=item['capacity']).first()
        entry = {
            **item,
            'game': game,
            'capacity_meta': capacity,
            'offers': offers,
        }
        if offers:
            coverable.append(entry)
        else:
            uncovered.append(item['key'])

    if not coverable:
        return {
            'plans': [],
            'recommended': None,
            'uncovered': uncovered,
            'message': 'هیچ‌کدام از بازی‌ها در فروشگاه‌ها موجود نیست',
        }

    store_ids = sorted({o.store_id for g in coverable for o in g['offers']})

    def serialize_item(g, offer):
        return {
            'gameId': g['game_id'],
            'capacity': g['capacity'],
            'capacityMeta': {
                'id': g['capacity_meta'].id,
                'label': g['capacity_meta'].label,
                'short': g['capacity_meta'].short,
            }
            if g['capacity_meta']
            else None,
            'game': {
                'id': g['game'].id,
                'title': g['game'].title,
                'titleFa': g['game'].title_fa,
            }
            if g['game']
            else None,
            'storeId': offer.store_id,
            'store': {
                'id': offer.store.id,
                'name': offer.store.name,
                'nameFa': offer.store.name_fa,
            },
            'price': offer.price,
        }

    def make_groups(pairs):
        # pairs: list of (entry, offer)
        by_store = defaultdict(list)
        for g, offer in pairs:
            by_store[offer.store_id].append(serialize_item(g, offer))
        groups = []
        for store_id, items_list in by_store.items():
            store = Store.objects.get(id=store_id)
            subtotal = sum(i['price'] for i in items_list)
            groups.append(
                {
                    'storeId': store_id,
                    'store': {'id': store.id, 'name': store.name, 'nameFa': store.name_fa},
                    'items': items_list,
                    'subtotal': subtotal,
                }
            )
        return groups

    plans = []

    # 1) single store covering all
    for store_id in store_ids:
        pairs = []
        ok = True
        for g in coverable:
            offer = next((o for o in g['offers'] if o.store_id == store_id), None)
            if not offer:
                ok = False
                break
            pairs.append((g, offer))
        if ok:
            groups = make_groups(pairs)
            plans.append(
                {
                    'type': 'single',
                    'storeCount': 1,
                    'totalPrice': sum(gr['subtotal'] for gr in groups),
                    'groups': groups,
                }
            )

    # 2) best price per item
    pairs = [(g, g['offers'][0]) for g in coverable]
    groups = make_groups(pairs)
    plans.append(
        {
            'type': 'best-price',
            'storeCount': len(groups),
            'totalPrice': sum(gr['subtotal'] for gr in groups),
            'groups': groups,
        }
    )

    # 3) min stores greedy set cover
    remaining = {g['key'] for g in coverable}
    selected_stores = []
    while remaining:
        best_store = None
        best_cover = []
        for store_id in store_ids:
            cover = [
                g['key']
                for g in coverable
                if g['key'] in remaining
                and any(o.store_id == store_id for o in g['offers'])
            ]
            if len(cover) > len(best_cover):
                best_cover = cover
                best_store = store_id
        if not best_store:
            break
        selected_stores.append(best_store)
        remaining -= set(best_cover)

    assigned = set()
    pairs = []
    for store_id in selected_stores:
        for g in coverable:
            if g['key'] in assigned:
                continue
            offer = next((o for o in g['offers'] if o.store_id == store_id), None)
            if offer:
                pairs.append((g, offer))
                assigned.add(g['key'])
    groups = make_groups(pairs)
    plans.append(
        {
            'type': 'min-stores',
            'storeCount': len(groups),
            'totalPrice': sum(gr['subtotal'] for gr in groups),
            'groups': groups,
        }
    )

    # dedupe
    unique = []
    seen_plans = set()
    for plan in plans:
        key = '|'.join(
            sorted(
                f"{g['storeId']}:{','.join(sorted(i['gameId']+':'+str(i['capacity']) for i in g['items']))}"
                for g in plan['groups']
            )
        )
        if key in seen_plans:
            continue
        seen_plans.add(key)
        unique.append(plan)

    unique.sort(key=lambda p: (p['storeCount'], p['totalPrice']))
    recommended = unique[0] if unique else None
    message = (
        'همه بازی‌ها در یک فروشگاه موجود است'
        if recommended and recommended['storeCount'] == 1
        else f"پیشنهاد: سفارش از {recommended['storeCount'] if recommended else 0} فروشگاه"
    )

    return {
        'plans': unique,
        'recommended': recommended,
        'uncovered': uncovered,
        'message': message,
    }
