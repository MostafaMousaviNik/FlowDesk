def user_preferences(request):
    """
    Context processor to inject current theme, language, and calendar settings
    into all templates.
    """
    if request.user.is_authenticated:
        user = request.user
        return {
            'current_language': user.language,
            'current_calendar': user.calendar_system,
            'current_theme': user.theme,
            'current_currency': user.currency_symbol,
            'is_rtl': user.language == 'fa',
            'layout_dir': 'rtl' if user.language == 'fa' else 'ltr',
        }
    return {
        'current_language': 'fa',
        'current_calendar': 'jalali',
        'current_theme': 'dark',
        'current_currency': 'تومان',
        'is_rtl': True,
        'layout_dir': 'rtl',
    }
