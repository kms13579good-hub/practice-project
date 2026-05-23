from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Ticket, RoundResult
import random

# 회원가입
def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = User.objects.create_user(username=username, password=password)
        login(request, user)
        return redirect('index')
    return render(request, 'lottery/register.html')

# 로그인
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('index')
    return render(request, 'lottery/login.html')

# 로그아웃
def logout_view(request):
    logout(request)
    return redirect('login')

# 메인 페이지
@login_required
def index(request):
    tickets = Ticket.objects.filter(user=request.user)
    return render(request, 'lottery/index.html', {'tickets': tickets})

# 복권 구매
@login_required
def buy(request):
    if request.method == 'POST':
        is_auto = request.POST.get('is_auto') == 'true'
        if is_auto:
            numbers = sorted(random.sample(range(1, 46), 6))
        else:
            numbers = [int(request.POST[f'num{i}']) for i in range(1, 7)]
        numbers_str = ','.join(map(str, numbers))
        Ticket.objects.create(user=request.user, numbers=numbers_str, is_auto=is_auto)
        return redirect('index')
    return render(request, 'lottery/buy.html')

# 당첨 확인
@login_required
def check(request):
    latest_round = RoundResult.objects.filter(is_checked=True).order_by('-round_number').first()
    if not latest_round:
        return render(request, 'lottery/check.html', {'message': '아직 추첨이 진행되지 않았습니다.'})
    
    tickets = Ticket.objects.filter(user=request.user)
    results = []
    winning_numbers = set(latest_round.winning_numbers.split(','))
    
    for ticket in tickets:
        my_numbers = set(ticket.numbers.split(','))
        matched = len(my_numbers & winning_numbers)
        if matched == 6:
            rank = 1
        elif matched == 5:
            rank = 2
        elif matched == 4:
            rank = 3
        else:
            rank = 0
        
        if rank > 0:
            results.append({
                'ticket': ticket,
                'rank': rank,
                'matched': matched,
                'winning_numbers': latest_round.winning_numbers
            })
    
    return render(request, 'lottery/check.html', {
        'results': results,
        'round_number': latest_round.round_number,
        'winning_numbers': latest_round.winning_numbers
    })
