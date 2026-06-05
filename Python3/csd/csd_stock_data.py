# -*- coding:utf-8 -*-

__author__ = 'zzx'

from EmQuantAPI import *
from datetime import datetime
import traceback
import json
import os
import sys
import argparse
import configparser

# 添加上级目录到路径，以便导入data模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.stock_daily_quote import StockDailyQuote

def mainCallback(quantdata):
    """
    mainCallback 是主回调函数，可捕捉如下错误
    在start函数第三个参数位传入，该函数只有一个为c.EmQuantData类型的参数quantdata
    :param quantdata:c.EmQuantData
    :return:
    """
    print("mainCallback", str(quantdata))
    #登录掉线或者 登陆数达到上线（即登录被踢下线） 这时所有的服务都会停止
    if str(quantdata.ErrorCode) == "10001011" or str(quantdata.ErrorCode) == "10001009":
        print("Your account is disconnect. You can force login automatically here if you need.")
    #行情登录验证失败（每次连接行情服务器时需要登录验证）或者行情流量验证失败时，会取消所有订阅，用户需根据具体情况处理
    elif str(quantdata.ErrorCode) == "10001021" or str(quantdata.ErrorCode) == "10001022":
        print("Your all csq subscribe have stopped.")
    #行情服务器断线自动重连连续6次失败（1分钟左右）不过重连尝试还会继续进行直到成功为止，遇到这种情况需要确认两边的网络状况
    elif str(quantdata.ErrorCode) == "10002009":
        print("Your all csq subscribe have stopped, reconnect 6 times fail.")
    # 行情订阅遇到一些错误(这些错误会导致重连，错误原因通过日志输出，统一转换成EQERR_QUOTE_RECONNECT在这里通知)，正自动重连并重新订阅,可以做个监控
    elif str(quantdata.ErrorCode) == "10002012":
        print("csq subscribe break on some error, reconnect and request automatically.")
    # 资讯服务器断线自动重连连续6次失败（1分钟左右）不过重连尝试还会继续进行直到成功为止，遇到这种情况需要确认两边的网络状况
    elif str(quantdata.ErrorCode) == "10002014":
        print("Your all cnq subscribe have stopped, reconnect 6 times fail.")
    # 资讯订阅遇到一些错误(这些错误会导致重连，错误原因通过日志输出，统一转换成EQERR_INFO_RECONNECT在这里通知)，正自动重连并重新订阅,可以做个监控
    elif str(quantdata.ErrorCode) == "10002013":
        print("cnq subscribe break on some error, reconnect and request automatically.")
    # 资讯登录验证失败（每次连接资讯服务器时需要登录验证）或者资讯流量验证失败时，会取消所有订阅，用户需根据具体情况处理
    elif str(quantdata.ErrorCode) == "10001024" or str(quantdata.ErrorCode) == "10001025":
        print("Your all cnq subscribe have stopped.")
    else:
        pass

def write_to_log(data, log_file):
    """将数据写入日志文件"""
    try:
        log_data = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'codes': data.Codes,
            'indicators': data.Indicators,
            'dates': data.Dates,
            'data': {}
        }
        
        # 转换数据格式
        for code in data.Codes:
            log_data['data'][code] = {}
            for i, indicator in enumerate(data.Indicators):
                log_data['data'][code][indicator] = data.Data[code][i]
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)
        
        print(f"数据已写入日志文件: {log_file}")
        return True
    except Exception as e:
        print(f"写入日志文件失败: {e}")
        return False

def convert_to_db_format(csd_data):
    """将csd数据转换为数据库格式"""
    db_records = []
    
    for code in csd_data.Codes:
        for date_idx, date in enumerate(csd_data.Dates):
            record = {
                'code': code,
                'trade_date': date,
                'open': 0.0000,
                'high': 0.0000,
                'low': 0.0000,
                'close': 0.0000,
                'pre_close': 0.0000,
                'change': 0.0000,
                'pct_change': 0.0000,
                'volume': 0.0000,
                'amount': 0.0000,
                'turnover': 0.0000,
                'avg_price': 0.0000
            }
            
            # 根据指标名称映射到数据库字段
            for i, indicator in enumerate(csd_data.Indicators):
                value = csd_data.Data[code][i][date_idx]
                indicator_upper = indicator.upper()
                
                if indicator_upper == 'OPEN':
                    record['open'] = float(value) if value else 0.0000
                elif indicator_upper == 'CLOSE':
                    record['close'] = float(value) if value else 0.0000
                elif indicator_upper == 'HIGH':
                    record['high'] = float(value) if value else 0.0000
                elif indicator_upper == 'LOW':
                    record['low'] = float(value) if value else 0.0000
            
            # 计算涨跌额和涨跌幅（如果有前收盘价）
            if record['pre_close'] > 0 and record['close'] > 0:
                record['change'] = round(record['close'] - record['pre_close'], 4)
                record['pct_change'] = round((record['change'] / record['pre_close']) * 100, 4)
            
            # 计算均价
            if record['volume'] > 0 and record['amount'] > 0:
                record['avg_price'] = round(record['amount'] / record['volume'], 4)
            
            db_records.append(record)
    
    return db_records

def insert_to_database(stock_quote, records):
    """将记录插入数据库"""
    success_count = 0
    error_count = 0
    
    for record in records:
        try:
            # 检查记录是否已存在
            if stock_quote.exists(record['code'], record['trade_date']):
                # 如果存在则更新
                update_data = {
                    'open': record['open'],
                    'high': record['high'],
                    'low': record['low'],
                    'close': record['close'],
                    'pre_close': record['pre_close'],
                    'change': record['change'],
                    'pct_change': record['pct_change'],
                    'volume': record['volume'],
                    'amount': record['amount'],
                    'turnover': record['turnover'],
                    'avg_price': record['avg_price']
                }
                result = stock_quote.update_by_code_date(record['code'], record['trade_date'], update_data)
                if result:
                    success_count += 1
                    print(f"更新记录成功: {record['code']} {record['trade_date']}")
                else:
                    error_count += 1
                    print(f"更新记录失败: {record['code']} {record['trade_date']}")
            else:
                # 如果不存在则插入
                result = stock_quote.insert(record)
                if result:
                    success_count += 1
                    print(f"插入记录成功: {record['code']} {record['trade_date']}")
                else:
                    error_count += 1
                    print(f"插入记录失败: {record['code']} {record['trade_date']}")
        except Exception as e:
            error_count += 1
            print(f"处理记录失败 {record['code']} {record['trade_date']}: {e}")
    
    return success_count, error_count

def fetch_stock_data(stock_quote, codes, indicators, start_date, end_date, options, log_file):
    """获取股票数据并处理（返回布尔值）"""
    success, failed = fetch_stock_data_batch(stock_quote, codes, indicators, start_date, end_date, options, log_file)
    return success > 0

def fetch_stock_data_batch(stock_quote, codes, indicators, start_date, end_date, options, log_file):
    """获取股票数据并处理（返回成功和失败数量）"""
    print(f"开始获取股票数据")
    print(f"股票代码: {codes}")
    print(f"指标: {indicators}")
    print(f"日期范围: {start_date} 至 {end_date}")
    print(f"参数: {options}")
    
    # 调用csd方法获取数据
    data = c.csd(codes, indicators, start_date, end_date, options)
    
    if not isinstance(data, c.EmQuantData):
        print(f"数据格式错误: {data}")
        return 0, 0
    
    if data.ErrorCode != 0:
        print(f"请求csd失败: {data.ErrorMsg}")
        return 0, 0
    
    print(f"成功获取数据:")
    print(f"股票数量: {len(data.Codes)}")
    print(f"指标数量: {len(data.Indicators)}")
    print(f"日期数量: {len(data.Dates)}")
    
    # 显示部分数据
    print(f"\n数据预览:")
    for code in data.Codes[:2]:  # 只显示前2个股票
        print(f"股票: {code}")
        for i, indicator in enumerate(data.Indicators):
            print(f"  {indicator}: {data.Data[code][i][:3]}...")  # 只显示前3个日期的数据
    
    # 写入日志文件
    if not write_to_log(data, log_file):
        print("写入日志文件失败")
    
    # 转换为数据库格式
    db_records = convert_to_db_format(data)
    print(f"\n转换后的数据库记录数: {len(db_records)}")
    
    # 插入数据库
    success_count, error_count = insert_to_database(stock_quote, db_records)
    
    print(f"\n数据处理完成")
    print(f"成功: {success_count} 条")
    print(f"失败: {error_count} 条")
    
    return success_count, error_count

def load_config(config_file='config/csd.config'):
    """加载配置文件"""
    config = configparser.ConfigParser()
    
    # 获取配置文件路径（相对于项目根目录）
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_path = os.path.join(project_root, config_file)
    
    if not os.path.exists(config_path):
        print(f"配置文件不存在: {config_path}")
        return None
    
    config.read(config_path, encoding='utf-8')
    return config

def parse_stock_codes(codes_str):
    """解析股票代码，支持多行格式"""
    codes = []
    for line in codes_str.split('\n'):
        line = line.strip()
        if line and not line.startswith(';'):  # 跳过注释和空行
            codes.extend([code.strip() for code in line.split(',') if code.strip()])
    return codes

def main():
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='CSD股票数据获取程序')
    parser.add_argument('--config', type=str, default='config/csd.config', help='配置文件路径（相对于项目根目录）')
    parser.add_argument('--username', type=str, help='EmQuantAPI用户名（覆盖配置文件）')
    parser.add_argument('--password', type=str, help='EmQuantAPI密码（覆盖配置文件）')
    parser.add_argument('--codes', type=str, help='股票代码（覆盖配置文件，多个用逗号分隔）')
    parser.add_argument('--start-date', type=str, help='开始日期（覆盖配置文件）')
    parser.add_argument('--end-date', type=str, help='结束日期（覆盖配置文件）')
    args = parser.parse_args()
    
    # 加载配置文件
    config = load_config(args.config)
    if not config:
        print("无法加载配置文件，程序退出")
        return
    
    # 获取配置
    username = args.username if args.username else config.get('login', 'username', fallback='')
    password = args.password if args.password else config.get('login', 'password', fallback='')
    stock_codes_str = args.codes if args.codes else config.get('stock', 'codes', fallback='')
    start_date = args.start_date if args.start_date else config.get('date', 'start_date', fallback='2026-03-04')
    end_date = args.end_date if args.end_date else config.get('date', 'end_date', fallback='2026-06-04')
    period = config.get('csd', 'period', fallback='1')
    adjustflag = config.get('csd', 'adjustflag', fallback='3')
    curtype = config.get('csd', 'curtype', fallback='1')
    order = config.get('csd', 'order', fallback='1')
    market = config.get('csd', 'market', fallback='CNSESH')
    log_dir = config.get('output', 'log_dir', fallback='logs')
    batch_size = int(config.get('output', 'batch_size', fallback='10'))
    indicators = 'OPEN,CLOSE,HIGH,LOW'  # 固定指标：开盘价、收盘价、最高价、最低价
    
    # 处理股票代码列表
    stock_code_list = parse_stock_codes(stock_codes_str)
    
    if not stock_code_list:
        print("错误：未配置股票代码，请在配置文件中设置codes参数")
        return
    
    if not username or not password:
        print("错误：未配置用户名或密码，请在配置文件中设置username和password参数")
        return
    
    # 创建logs目录
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    logs_dir = os.path.join(project_root, log_dir)
    os.makedirs(logs_dir, exist_ok=True)
    
    # 初始化数据库连接
    stock_quote = StockDailyQuote()
    
    # 构建csd参数
    csd_options = f"period={period},adjustflag={adjustflag},curtype={curtype},order={order},market={market}"
    
    # 打印配置信息
    print(f"\n{'='*60}")
    print(f"配置信息")
    print(f"{'='*60}")
    print(f"用户名: {username}")
    print(f"股票数量: {len(stock_code_list)}")
    print(f"指标: {indicators}")
    print(f"日期范围: {start_date} 至 {end_date}")
    print(f"csd参数: {csd_options}")
    print(f"日志目录: {logs_dir}")
    print(f"{'='*60}\n")
    
    try:
        # 登录
        startoptions = "ForceLogin=1" + ",UserName=" + username + ",Password=" + password
        print(f"登录参数: {startoptions}")
        print("正在登录EmQuantAPI...")
        loginResult = c.start(startoptions, '', mainCallback)
        
        print(f"登录结果类型: {type(loginResult)}")
        if hasattr(loginResult, 'ErrorCode'):
            print(f"登录结果 ErrorCode: {loginResult.ErrorCode}")
            if loginResult.ErrorCode != 0:
                print(f"登录失败: {loginResult.ErrorCode}")
                if hasattr(loginResult, 'ErrorMsg'):
                    print(f"错误信息: {loginResult.ErrorMsg}")
                return
        else:
            print(f"登录结果: {loginResult}")
        
        print("登录成功！")
        
        # 生成日志文件名（带时间戳）
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 分批处理股票代码（每次处理batch_size只股票，避免请求过大）
        total_success = 0
        total_failed = 0
        
        for i in range(0, len(stock_code_list), batch_size):
            batch_codes = stock_code_list[i:i+batch_size]
            batch_codes_str = ','.join(batch_codes)
            
            print(f"\n{'='*60}")
            print(f"处理批次 {i//batch_size + 1}: {len(batch_codes)} 只股票")
            print(f"股票代码: {batch_codes_str}")
            print(f"{'='*60}\n")
            
            log_file = os.path.join(logs_dir, f'csd_batch_{i//batch_size + 1}_{timestamp}.json')
            
            success, failed = fetch_stock_data_batch(
                stock_quote,
                batch_codes_str,
                indicators,
                start_date,
                end_date,
                csd_options,
                log_file
            )
            
            total_success += success
            total_failed += failed
        
        print(f"\n{'='*60}")
        print(f"全部批次处理完成")
        print(f"总成功: {total_success} 条")
        print(f"总失败: {total_failed} 条")
        print(f"{'='*60}\n")
        
    except Exception as ee:
        print("程序执行错误:", ee)
        traceback.print_exc()
    finally:
        # 退出登录
        print("\n正在退出登录...")
        try:
            c.stop()
        except:
            pass
        print("程序执行完成")

if __name__ == "__main__":
    main()