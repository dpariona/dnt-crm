class ClienteViewSet(viewsets.ModelViewSet):
    serializer_class = ClienteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cliente.objects.all()

    def perform_create(self, serializer):
        serializer.save(empresa_id=self.request.empresa_id)