from rest_framework import viewsets, status
from .models import User, Record
from .serializers import UserSerializer, RecordSerializer
from .permissions import IsAdmin, IsAdminOrReadOnlyForOthers, IsAnalystOrAdmin
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Sum, Q
from django.db.models.functions import TruncMonth


class UserViewSet(viewsets.ModelViewSet):
    """User management - admin only."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdmin]


class RecordViewSet(viewsets.ModelViewSet):
    """CRUD for financial records.

    - Create/Update/Delete: admin only
    - Read: all authenticated users
    Supports filtering by `type`, `category`, and `date` via query params.
    """
    queryset = Record.objects.all()
    serializer_class = RecordSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnlyForOthers]

    def get_queryset(self):
        queryset = Record.objects.all()
        q_type = self.request.query_params.get('type')
        category = self.request.query_params.get('category')
        date = self.request.query_params.get('date')
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')

        if q_type:
            queryset = queryset.filter(type=q_type)
        if category:
            queryset = queryset.filter(category__iexact=category)
        if date:
            queryset = queryset.filter(date=date)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)

        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DashboardView(APIView):
    """Aggregated numbers for dashboard. Analysts and admins can access."""
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        # Basic totals
        income = Record.objects.filter(type='income').aggregate(total=Sum('amount'))['total'] or 0
        expense = Record.objects.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0

        # Category-wise totals
        category_qs = (
            Record.objects
            .values('category')
            .annotate(
                total=Sum('amount'),
                income=Sum('amount', filter=Q(type='income')),
                expense=Sum('amount', filter=Q(type='expense')),
            )
            .order_by('-total')
        )
        category_totals = [
            {
                'category': r['category'],
                'total': r['total'] or 0,
                'income': r.get('income') or 0,
                'expense': r.get('expense') or 0,
            }
            for r in category_qs
        ]

        # Recent activity (last 5 records)
        recent_qs = Record.objects.select_related('created_by').order_by('-date', '-id')[:5]
        recent_activity = RecordSerializer(recent_qs, many=True).data

        # Monthly trends (group by month) - limit to last 6 months
        months_qs = (
            Record.objects
            .annotate(month=TruncMonth('date'))
            .values('month')
            .annotate(
                income=Sum('amount', filter=Q(type='income')),
                expense=Sum('amount', filter=Q(type='expense')),
            )
            .order_by('-month')
        )
        monthly_trends = []
        for r in list(months_qs[:6])[::-1]:
            month = r['month']
            monthly_trends.append({
                'month': month.strftime('%Y-%m') if month else None,
                'income': r.get('income') or 0,
                'expense': r.get('expense') or 0,
            })

        return Response({
            "total_income": income,
            "total_expense": expense,
            "net_balance": income - expense,
            "category_totals": category_totals,
            "recent_activity": recent_activity,
            "monthly_trends": monthly_trends,
        }, status=status.HTTP_200_OK)