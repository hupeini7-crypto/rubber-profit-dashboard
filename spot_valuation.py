"""同一报价日的泰混现货、美元折算与 RU/NR 估值对照。"""

from datetime import datetime
from math import isfinite
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string


SPOT_SHEET = '钢炼调用-泰混现货'
MARKET_SHEET = '钢联-现货 现现价差'
FUTURES_SHEET = 'NR RU'
WIND_SHEET = 'wind调用'
TAX_FACTOR = 1.13  # 与工作簿 NR RU 表的含税比较口径一致
RU_CHART_TAX_FACTOR = 1.09
USD_CHART_RATE = 6.66
USD_CHART_ADJUSTMENT = 88.5
MONTH_COLUMNS = dict(zip((f'month_{m:02d}' for m in range(1, 13)), 'FGHIJKLMNOPQ', strict=True))
SPOT_COLUMNS = {**MONTH_COLUMNS, 'usd_near': 'R', 'thai_standard': 'S',
                'usd_far': 'AA', 'full_old': 'Y', 'grade_two': 'Z'}
WIND_RU_COLUMNS = dict(zip(MONTH_COLUMNS, ['AI','AJ','AK','AL','AM','AN','AO','AP','AQ','AR','AS','AT'], strict=True))
WIND_NR_COLUMNS = dict(zip(MONTH_COLUMNS, ['BA','BB','BC','BD','BE','BF','BG','BH','BI','BJ','BK','BL'], strict=True))


def daily_prices(sheet, date_column, columns, *, start_row, cutoff):
    """读取有效观测。相同日期沿用工作簿 VLOOKUP 的首条匹配口径。"""
    first = column_index_from_string(date_column)
    offsets = {name: column_index_from_string(col) - first for name, col in columns.items()}
    last = first + max(offsets.values())
    results = {}
    for row in sheet.iter_rows(min_row=start_row, min_col=first, max_col=last, values_only=True):
        stamp = row[0]
        if not isinstance(stamp, datetime) or stamp.date() > cutoff:
            continue
        prices = {}
        for name, index in offsets.items():
            value = row[index]
            prices[name] = value if type(value) in (float, int) and isfinite(value) and value > 0 else None
        results.setdefault(stamp.date(), prices)
    return results


def check_headers(sheet, row, expected):
    for col, label in expected.items():
        if sheet[f'{col}{row}'].value != label:
            raise ValueError(f'{sheet.title}!{col}{row} 应为 {label}，请核对列口径。')


def difference(a, b):
    return round(a - b, 2) if a is not None and b is not None else None


def valuation_leg(usd, cny, ru, nr, fx):
    usd_cny = usd * fx if usd is not None and fx is not None else None
    taxed = usd_cny * TAX_FACTOR if usd_cny is not None else None
    return {
        'usd': usd, 'usd_cny': usd_cny, 'usd_cny_taxed': taxed,
        'cny_mix': cny, 'ru': ru, 'nr': nr,
        'usd_cny_minus_nr': difference(usd_cny, nr),
        'domestic_premium': difference(cny, taxed),
        'ru_basis': difference(cny, ru),
        'ru_nr': difference(ru, nr),
        'ru_nr_taxed': difference(ru, nr * TAX_FACTOR if nr is not None else None),
    }


def delivery_month(day, months_ahead=0):
    year, month = divmod(day.year * 12 + day.month - 1 + months_ahead, 12)
    return {'year': year, 'month': month + 1}


def whole_rubber_spreads(full, near, far):
    return {
        'full': full,
        'full_ru05': difference(full, far['ru']),
        'usd_near_full': difference(near['usd_cny_taxed'], full),
        'cny_near_full': difference(near['cny_mix'], full),
    }


def daily_valuation(day, prices, fx, ru, nr):
    near_delivery = delivery_month(day)
    far_delivery = delivery_month(day, 3)
    near_mix = prices[f"month_{near_delivery['month']:02d}"]
    far_mix = prices[f"month_{far_delivery['month']:02d}"]
    near = valuation_leg(prices['usd_near'], near_mix, ru.get('near'), nr.get('near'), fx)
    far = valuation_leg(prices['usd_far'], far_mix, ru.get('far'), nr.get('far'), fx)
    calendar = {key: difference(far[key], value) for key, value in near.items()}
    calendar['ru_01_minus_05'] = difference(near['ru'], far['ru'])
    return near, far, calendar


def spot_history(days, spot, fx_by_date, ru_by_date, nr_by_date, whole_by_date):
    """按报价日重算各组走势。老全乳与江苏市场全乳各自保留独立历史。"""
    history = {'dates': [], 'near': {}, 'far': {}, 'calendar': {}, 'months': {},
               'whole_old': {}, 'whole_market': {}, 'grade': {}, 'rates': {}}
    empty_spot = dict.fromkeys(SPOT_COLUMNS)
    for day in days:
        prices = spot.get(day, empty_spot)
        fx = fx_by_date.get(day, {}).get('fx')
        near, far, calendar = daily_valuation(day, prices, fx,
                                             ru_by_date.get(day, {}), nr_by_date.get(day, {}))
        grade = prices['grade_two']
        whole_market = whole_by_date.get(day, {}).get('full_market')
        history['dates'].append(day.isoformat())
        fields = {
            'near': near, 'far': far, 'calendar': calendar,
            'months': {key: prices[key] for key in MONTH_COLUMNS},
            'whole_old': whole_rubber_spreads(prices['full_old'], near, far),
            'whole_market': whole_rubber_spreads(whole_market, near, far),
            'grade': {'grade_two': grade, 'grade_two_ru01': difference(grade, near['ru'])},
            'rates': {'fx': fx},
        }
        for group, values in fields.items():
            for key, value in values.items():
                decimals = 4 if group == 'rates' else 2
                history[group].setdefault(key, []).append(round(value, decimals) if value is not None else None)
    for group, fields in history.items():
        if group == 'dates':
            continue
        for key, values in fields.items():
            start = next((i for i, value in enumerate(values) if value is not None), len(values))
            fields[key] = {'start': start, 'values': values[start:]}
    return history


def price_structure(prices, ru_curve, nr_curve, near, far, fx):
    """复用 wind调用 图的六条序列与折算口径，按报价日滚动美元点位。"""
    def divided(value, factor):
        return value / factor if value is not None else None

    def point(month, value):
        return [value if index == month else None for index in range(1, 13)]

    return {
        'ru': [divided(ru_curve.get(key), RU_CHART_TAX_FACTOR) for key in MONTH_COLUMNS],
        'nr': [nr_curve.get(key) for key in MONTH_COLUMNS],
        'thai_mix': [divided(prices[key], TAX_FACTOR) for key in MONTH_COLUMNS],
        'usd_mix': point(far['month'], prices['usd_far'] * USD_CHART_RATE + USD_CHART_ADJUSTMENT
                         if prices['usd_far'] is not None else None),
        'thai_standard': point(near['month'], prices['thai_standard'] * fx
                               if prices['thai_standard'] is not None and fx is not None else None),
        'near_mix': point(near['month'], prices['usd_near'] * fx
                          if prices['usd_near'] is not None and fx is not None else None),
        'ru_tax_factor': RU_CHART_TAX_FACTOR,
        'usd_rate': USD_CHART_RATE,
        'usd_adjustment': USD_CHART_ADJUSTMENT,
    }


def build_spot_valuation(path, *, cutoff=None):
    path = Path(path)
    if not path.is_file():
        return {'asof': None, 'status': '暂未读取到估值工作簿。'}
    if cutoff is None:
        cutoff = datetime.now(ZoneInfo('Asia/Shanghai')).date()

    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    try:
        spot_tab = book[SPOT_SHEET]
        market_tab = book[MARKET_SHEET]
        futures_tab = book[FUTURES_SHEET]
        wind_tab = book[WIND_SHEET]
        check_headers(spot_tab, 2, {
            **{col: f'泰混{month}月' for month, col in enumerate(MONTH_COLUMNS.values(), 1)},
            'R': '泰混近港', 'S': '泰标近港', 'AA': '远月美金', 'Z': '达标标二',
        })
        full_header = spot_tab['Y2'].value
        if not isinstance(full_header, str) or not re.fullmatch(r'云象\d{0,4}老全乳', full_header):
            raise ValueError(f'{SPOT_SHEET}!Y2 应为云象老全乳报价，请核对列口径。')
        check_headers(market_tab, 2, {
            'M': '中国：美元兑人民币：中间价（日）',
            'F': '天然橡胶：云南产：SCRWF：市场价：江苏（日）',
        })
        check_headers(futures_tab, 2, {
            'BB': 'SHFE：标准胶：20#：01合约：收盘价（日）',
            'BF': 'SHFE：标准胶：20#：05合约：收盘价（日）',
            'BO': 'SHFE：天然橡胶：01合约：收盘价（日）',
            'BP': 'SHFE：天然橡胶：05合约：收盘价（日）',
        })
        check_headers(wind_tab, 1, {'AH': '实际日期输出', 'AZ': '实际日期输出'})
        contracts = {}
        for columns, product, exchange in [(WIND_RU_COLUMNS, 'RU', 'SHF'), (WIND_NR_COLUMNS, 'NR', 'INE')]:
            contracts[product.lower()] = []
            for month, col in enumerate(columns.values(), 1):
                header = wind_tab[f'{col}1'].value
                if not isinstance(header, str) or not re.fullmatch(rf'{product}\d{{2}}{month:02d}\.{exchange}', header):
                    raise ValueError(f'{WIND_SHEET}!{col}1 应为 {product}{month:02d} 对应合约，请核对列口径。')
                contracts[product.lower()].append(header.split('.')[0])
        spot = daily_prices(spot_tab, 'E', SPOT_COLUMNS, start_row=3, cutoff=cutoff)
        # 期货、汇率和市场全乳的日期各走各的日期列，禁止按物理行号拼接。
        fx_by_date = daily_prices(market_tab, 'J', {'fx': 'M'}, start_row=4, cutoff=cutoff)
        whole_by_date = daily_prices(market_tab, 'A', {'full_market': 'F'}, start_row=4, cutoff=cutoff)
        ru_by_date = daily_prices(futures_tab, 'BN', {'near': 'BO', 'far': 'BP'}, start_row=5, cutoff=cutoff)
        nr_by_date = daily_prices(futures_tab, 'BA', {'near': 'BB', 'far': 'BF'}, start_row=5, cutoff=cutoff)
        wind_ru_by_date = daily_prices(wind_tab, 'AH', WIND_RU_COLUMNS, start_row=2, cutoff=cutoff)
        wind_nr_by_date = daily_prices(wind_tab, 'AZ', WIND_NR_COLUMNS, start_row=2, cutoff=cutoff)
    finally:
        book.close()

    quote_fields = (*MONTH_COLUMNS, 'usd_near', 'usd_far')
    quote_days = [day for day, row in spot.items() if any(row[key] is not None for key in quote_fields)]
    if not quote_days:
        return {'asof': None, 'status': '指定工作表暂无可用泰混报价。'}
    asof = max(quote_days)
    history_days = sorted({day for source in (spot, ru_by_date, nr_by_date, whole_by_date)
                           for day, row in source.items() if day <= asof and any(row.values())})

    prices = spot[asof]
    fx = fx_by_date.get(asof, {}).get('fx')
    near, far, calendar = daily_valuation(asof, prices, fx, ru_by_date.get(asof, {}), nr_by_date.get(asof, {}))
    near_delivery, far_delivery = delivery_month(asof), delivery_month(asof, 3)
    structure = price_structure(prices, wind_ru_by_date.get(asof, {}), wind_nr_by_date.get(asof, {}),
                                near_delivery, far_delivery, fx)
    structure['contracts'] = contracts
    futures_asof = max((day for day in ru_by_date.keys() & nr_by_date.keys()
                        if all(ru_by_date[day].values()) and all(nr_by_date[day].values())), default=None)

    full_old = prices['full_old']
    full_market = whole_by_date.get(asof, {}).get('full_market')
    full = full_old if full_old is not None else full_market
    full_label = full_header if full_old is not None else '云南全乳（江苏市场参考）'
    grade_two = prices['grade_two']
    month_order = sorted(range(1, 13), key=lambda m: (m - asof.month) % 12)
    return {
        'asof': asof.isoformat(), 'futures_asof': futures_asof.isoformat() if futures_asof else None,
        'fx': fx, 'tax_factor': TAX_FACTOR, 'near': near, 'far': far,
        'near_delivery': near_delivery, 'far_delivery': far_delivery, 'structure': structure,
        'months': [{'month': month, 'price': prices[f'month_{month:02d}']} for month in month_order
                   if prices[f'month_{month:02d}'] is not None],
        'calendar': {key: value for key, value in calendar.items() if key != 'ru_01_minus_05'},
        'ru_01_minus_05': calendar['ru_01_minus_05'],
        'spot': {
            **whole_rubber_spreads(full, near, far),
            'full_label': full_label, 'full_old': full_old, 'full_header': full_header,
            'grade_two': grade_two,
            'grade_two_ru01': difference(grade_two, near['ru']),
        },
        'history': spot_history(history_days, spot, fx_by_date, ru_by_date, nr_by_date, whole_by_date),
    }
