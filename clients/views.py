import csv
import io
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.utils import timezone

from .models import Client
from .forms import ClientForm


@login_required
def dashboard(request):
    now = timezone.now()
    total = Client.objects.count()
    active = Client.objects.filter(status='active').count()
    inactive = Client.objects.filter(status='inactive').count()
    pending = Client.objects.filter(status='pending').count()
    recent = Client.objects.order_by('-created_at')[:8]

    # Last 12 months growth
    start = (now.replace(day=1) - timedelta(days=365)).replace(day=1)
    rows = (Client.objects.filter(created_at__gte=start)
            .annotate(m=TruncMonth('created_at'))
            .values('m').annotate(c=Count('id')).order_by('m'))
    by_month = {r['m'].strftime('%Y-%m'): r['c'] for r in rows}

    labels, data = [], []
    cur = start
    for _ in range(13):
        key = cur.strftime('%Y-%m')
        labels.append(cur.strftime('%b %Y'))
        data.append(by_month.get(key, 0))
        # advance one month
        year = cur.year + (1 if cur.month == 12 else 0)
        month = 1 if cur.month == 12 else cur.month + 1
        cur = cur.replace(year=year, month=month)

    return render(request, 'clients/dashboard.html', {
        'total': total, 'active': active, 'inactive': inactive, 'pending': pending,
        'recent': recent, 'chart_labels': labels, 'chart_data': data,
    })


@login_required
def register_client(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            messages.success(request, f'Client "{client.full_name}" registered successfully.')
            return redirect('client_directory')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = ClientForm()
    return render(request, 'clients/register.html', {'form': form})


@login_required
def client_directory(request):
    qs = Client.objects.all()
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'clients/directory.html', {'page_obj': page})


@login_required
def search_client(request):
    q = request.GET.get('q', '').strip()
    results = []
    if q:
        results = Client.objects.filter(
            Q(full_name__icontains=q) | Q(email__icontains=q) |
            Q(phone__icontains=q) | Q(client_id__icontains=q)
        )
    return render(request, 'clients/search.html', {'q': q, 'results': results})


def _filter_report(request):
    qs = Client.objects.all()
    start = request.GET.get('start')
    end = request.GET.get('end')
    status = request.GET.get('status')
    if start:
        qs = qs.filter(created_at__date__gte=start)
    if end:
        qs = qs.filter(created_at__date__lte=end)
    if status:
        qs = qs.filter(status=status)
    return qs


@login_required
def client_report(request):
    qs = _filter_report(request)
    return render(request, 'clients/report.html', {
        'results': qs,
        'start': request.GET.get('start', ''),
        'end': request.GET.get('end', ''),
        'status': request.GET.get('status', ''),
        'status_choices': Client.STATUS_CHOICES,
    })


@login_required
def export_csv(request):
    qs = _filter_report(request)
    resp = HttpResponse(content_type='text/csv')
    resp['Content-Disposition'] = 'attachment; filename="clients.csv"'
    w = csv.writer(resp)
    w.writerow(['Client ID', 'Full Name', 'Email', 'Phone', 'Company',
                'City', 'Country', 'Status', 'Created At'])
    for c in qs:
        w.writerow([c.client_id, c.full_name, c.email, c.phone, c.company,
                    c.city, c.country, c.get_status_display(),
                    c.created_at.strftime('%Y-%m-%d %H:%M')])
    return resp


@login_required
def export_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

    qs = _filter_report(request)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), title='Client Report')
    styles = getSampleStyleSheet()
    story = [Paragraph('Client Report', styles['Title']), Spacer(1, 12)]

    data = [['Client ID', 'Full Name', 'Email', 'Phone', 'Company', 'Status', 'Created']]
    for c in qs:
        data.append([c.client_id, c.full_name, c.email, c.phone,
                     c.company or '-', c.get_status_display(),
                     c.created_at.strftime('%Y-%m-%d')])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f7fb')]),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(table)
    doc.build(story)

    resp = HttpResponse(buf.getvalue(), content_type='application/pdf')
    resp['Content-Disposition'] = 'attachment; filename="clients.pdf"'
    return resp


@login_required
def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk)
    return render(request, 'clients/detail.html', {'client': client})


@login_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client updated successfully.')
            return redirect('client_detail', pk=client.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = ClientForm(instance=client)
    return render(request, 'clients/edit.html', {'form': form, 'client': client})


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        client.delete()
        messages.success(request, 'Client deleted.')
        return redirect('client_directory')
    return render(request, 'clients/delete.html', {'client': client})
