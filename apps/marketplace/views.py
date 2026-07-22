from rest_framework import generics, views, response
from apps.marketplace.models import Store, Capacity, SyncMeta
from apps.catalog.serializers import StoreSerializer, CapacitySerializer, SyncMetaSerializer


class StoreListView(generics.ListAPIView):
    queryset = Store.objects.filter(is_active=True)
    serializer_class = StoreSerializer


class CapacityListView(generics.ListAPIView):
    queryset = Capacity.objects.all()
    serializer_class = CapacitySerializer


class SyncMetaView(views.APIView):
    def get(self, request):
        meta = SyncMeta.objects.filter(key='offers').first()
        if not meta:
            return response.Response(
                {'synced_at': None, 'offer_count': 0, 'stores': []}
            )
        return response.Response(SyncMetaSerializer(meta).data)
