from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path
from django.contrib import messages
from .models import Ticket, RoundResult
import random

@admin.register(RoundResult)
class RoundResultAdmin(admin.ModelAdmin):
    list_display = ['round_number', 'winning_numbers', 'first_count', 'second_count', 'third_count', 'is_checked', 'created_at']

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('draw/', self.draw, name='draw'),
            path('check-winners/', self.check_winners, name='check-winners'),
            path('next-round/', self.next_round, name='next-round'),
        ]
        return custom_urls + urls

    def draw(self, request):
        current_round = RoundResult.objects.order_by('-round_number').first()
        
        if current_round and not current_round.is_checked:
            messages.error(request, f'{current_round.round_number}회차 당첨자 확인을 먼저 완료해주세요.')
            return redirect('..')
        
        if current_round:
            next_round_number = current_round.round_number + 1
        else:
            next_round_number = 1
        
        numbers = sorted(random.sample(range(1, 46), 6))
        numbers_str = ','.join(map(str, numbers))
        RoundResult.objects.create(round_number=next_round_number, winning_numbers=numbers_str)
        messages.success(request, f'{next_round_number}회차 추첨 완료! 당첨번호: {numbers_str}')
        return redirect('..')

    def check_winners(self, request):
        current_round = RoundResult.objects.filter(is_checked=False).order_by('-round_number').first()
        
        if not current_round:
            messages.error(request, '추첨을 먼저 진행해주세요.')
            return redirect('..')
        
        tickets = Ticket.objects.all()
        winning_numbers = set(current_round.winning_numbers.split(','))
        first_winners = []
        second_winners = []
        third_winners = []
        
        for ticket in tickets:
            my_numbers = set(ticket.numbers.split(','))
            matched = len(my_numbers & winning_numbers)
            if matched == 6:
                first_winners.append(ticket.user.username)
            elif matched == 5:
                second_winners.append(ticket.user.username)
            elif matched == 4:
                third_winners.append(ticket.user.username)
        
        current_round.first_winners = ','.join(first_winners)
        current_round.second_winners = ','.join(second_winners)
        current_round.third_winners = ','.join(third_winners)
        current_round.first_count = len(first_winners)
        current_round.second_count = len(second_winners)
        current_round.third_count = len(third_winners)
        current_round.is_checked = True
        current_round.save()
        messages.success(request, f'1등: {len(first_winners)}명, 2등: {len(second_winners)}명, 3등: {len(third_winners)}명')
        return redirect('..')

    def next_round(self, request):
        current_round = RoundResult.objects.order_by('-round_number').first()
        
        if not current_round:
            messages.error(request, '추첨을 먼저 진행해주세요.')
            return redirect('..')
        
        if not current_round.is_checked:
            messages.error(request, f'{current_round.round_number}회차 당첨자 확인을 먼저 완료해주세요.')
            return redirect('..')
        
        Ticket.objects.all().delete()
        messages.success(request, f'{current_round.round_number}회차 종료! 복권이 초기화되었습니다. 추첨 버튼으로 {current_round.round_number + 1}회차를 시작하세요.')
        return redirect('..')

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context['show_buttons'] = True
        return super().changelist_view(request, extra_context=extra_context)

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'numbers', 'is_auto', 'created_at']