from flask import Flask, render_template, request, redirect, url_for, send_file
import pandas as pd
import numpy as np
import os
import glob
import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = '/tmp/uploads'
app.config['OUTPUT_FOLDER'] = '/tmp/outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit
app.config['ALLOWED_EXTENSIONS'] = {'csv'}

# 创建必要的目录
for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER']]:
    if not os.path.exists(folder):
        os.makedirs(folder)

# 原始代码的核心逻辑
def process_files(upload_dir):
    print("🔄 开始处理数据...")
    
    # 1. 读取上传的CSV文件
    csv_files = sorted(glob.glob(os.path.join(upload_dir, '*.csv')))
    if len(csv_files) == 0:
        return None, "❌ 没有找到CSV文件！"
    
    print(f"📁 找到 {len(csv_files)} 个CSV文件:")
    for i, f in enumerate(csv_files, 1):
        print(f"  {i}. {os.path.basename(f)}")
    
    # 读取所有CSV文件（尝试不同编码）
    dataframes = []
    for csv_file in csv_files:
        try:
            df = pd.read_csv(csv_file)
            print(f"✅ {os.path.basename(csv_file)}: 使用UTF-8编码读取成功 ({len(df)}行)")
            dataframes.append(df)
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(csv_file, encoding='gbk')
                print(f"✅ {os.path.basename(csv_file)}: 使用GBK编码读取成功 ({len(df)}行)")
                dataframes.append(df)
            except Exception as e:
                print(f"❌ {os.path.basename(csv_file)}: 读取失败 - {e}")
        except Exception as e:
            print(f"❌ {os.path.basename(csv_file)}: 读取失败 - {e}")
    
    if len(dataframes) == 0:
        return None, "❌ 没有成功读取任何文件！"
    
    print(f"\n📊 成功读取 {len(dataframes)} 个文件！")
    
    # 显示第一个文件的列名
    print(f"\n🔍 第一个文件的列名: {dataframes[0].columns.tolist()}")
    
    # 2. Union All（合并所有文件）
    merged_df = pd.concat(dataframes, ignore_index=True)
    print(f"\n✅ 合并完成！总行数: {len(merged_df)}")
    
    # 3. 删除后面文件的首行（每个文件的第一行数据，保留第一个文件的表头）
    to_delete = []
    current_index = 0
    for i in range(1, len(dataframes)):  # 从第二个文件开始
        current_index += len(dataframes[i-1])
        to_delete.append(current_index)
    
    if to_delete:
        merged_df = merged_df.drop(to_delete).reset_index(drop=True)
        print(f"🗑️  删除后面 {len(to_delete)} 个文件的首行完成！剩余行数: {len(merged_df)}")
    
    # 4. 筛选品类（你的品类列就是'品类'）
    print("\n🎯 开始筛选品类...")
    print(f"品类列名: '品类'")
    
    # 目标品类
    target_categories = [
        '行车记录仪', '游戏软件', '专业音频', '声卡', 
        '潮流腕表', '打印机', '墨盒/墨粉', '硒鼓', '麦克风', '3D打印机'
    ]
    
    # 筛选数据
    if '品类' in merged_df.columns:
        mask = merged_df['品类'].isin(target_categories)
        filtered_df = merged_df[mask].copy()
        print(f"✅ 筛选完成！找到 {len(filtered_df)} 行数据")
        
        # 显示各品类数量
        category_stats = {}
        print("\n📊 各品类统计:")
        for cat in target_categories:
            count = (filtered_df['品类'] == cat).sum()
            if count > 0:
                print(f"  {cat}: {count}行")
                category_stats[cat] = count
    else:
        return None, f"❌ 找不到'品类'列！当前所有列名: {merged_df.columns.tolist()}"
    
    # 5. 只保留【物品编号】和【销售参考价】列（注意：是物品编号不是物品编码）
    print("\n🔄 开始保留指定列...")
    
    # 检查需要的列是否存在
    required_columns = []
    if '物品编号' in filtered_df.columns:
        required_columns.append('物品编号')
        print(f"✅ 找到列: 物品编号")
    else:
        return None, f"❌ 找不到【物品编号】列！可用列名: {filtered_df.columns.tolist()}"
    
    if '销售参考价' in filtered_df.columns:
        required_columns.append('销售参考价')
        print(f"✅ 找到列: 销售参考价")
    else:
        return None, f"❌ 找不到【销售参考价】列！可用列名: {filtered_df.columns.tolist()}"
    
    final_df = filtered_df[required_columns].copy()
    print(f"\n✅ 成功保留两列: {required_columns}")
    print(f"  数据形状: {final_df.shape[0]}行 × {final_df.shape[1]}列")
    
    # 6. 去除所有数据行的单引号（从第一行数据开始，即索引0开始）
    print("\n🧹 正在去除单引号...")
    if len(final_df) > 0:
        # 创建处理函数，去除所有单引号
        def clean_quotes(value):
            if isinstance(value, str):
                # 去除所有单引号（包括开头的单引号）
                return value.replace("'", "")
            return value
        
        # 对每一列进行处理，从第一行数据（索引0）开始
        for col in final_df.columns:
            final_df.loc[:, col] = final_df.loc[:, col].apply(clean_quotes)
        
        print(f"✅ 已去除所有数据行（共{len(final_df)}行）中的单引号")
        
        # 验证一下
        quote_count = 0
        for col in final_df.columns:
            if final_df[col].dtype == object:  # 字符串列
                quote_count += final_df[col].astype(str).str.contains("'", na=False).sum()
        print(f"  验证: 全表剩余单引号数量: {int(quote_count)}")
    else:
        print("⚠️  数据为空，跳过单引号处理")
    
    # 7. 生成输出文件名
    today = datetime.datetime.now()
    date_str = today.strftime('%m%d')  # 格式：0515
    output_filename = f'多科出库_{date_str}.xlsx'
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
    
    # 8. 保存最终结果为xlsx格式
    try:
        final_df.to_excel(output_path, index=False, engine='openpyxl')
        print(f"\n💾 最终结果已保存为: {output_filename}")
    except ImportError:
        print("⚠️  未安装openpyxl库，正在尝试安装...")
        import subprocess
        subprocess.check_call(['pip', 'install', 'openpyxl'])
        final_df.to_excel(output_path, index=False, engine='openpyxl')
        print(f"\n💾 最终结果已保存为: {output_filename}")
    except Exception as e:
        return None, f"❌ 保存文件失败: {e}"
    
    # 9. 准备返回结果
    result_stats = {
        'total_rows': len(final_df),
        'columns': final_df.columns.tolist(),
        'category_stats': category_stats,
        'output_filename': output_filename,
        'preview': final_df.head(10).to_dict('records')
    }
    
    print("\n" + "="*60)
    print("📋 最终处理结果详情")
    print("="*60)
    print(f"\n📊 数据摘要:")
    print(f"  总行数: {len(final_df)} 行")
    print(f"  总列数: {len(final_df.columns)} 列")
    print(f"  列名: {final_df.columns.tolist()}")
    print(f"\n💡 提示:")
    print(f"  1. 文件位置: {output_filename}")
    print(f"  2. 总数据量: {len(final_df)} 行")
    
    # 检查文件大小
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print(f"  3. 文件大小: {file_size/1024:.2f} KB")
    
    return result_stats, None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    # 清空之前的上传文件
    for folder in [app.config['UPLOAD_FOLDER']]:
        for file in os.listdir(folder):
            os.remove(os.path.join(folder, file))
    
    # 检查是否有文件上传
    if 'files' not in request.files:
        return redirect(url_for('index', error='请选择文件'))
    
    files = request.files.getlist('files')
    
    if not files or files[0].filename == '':
        return redirect(url_for('index', error='请选择文件'))
    
    # 保存上传的文件
    saved_files = 0
    for file in files:
        if file and '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']:
            clean_name = secure_filename(file.filename)
            filename = os.path.join(app.config['UPLOAD_FOLDER'], clean_name)
            file.save(filename)
            saved_files += 1

    if saved_files == 0:
        return redirect(url_for('index', error='请上传CSV格式文件'))
    
    # 处理文件
    result, error = process_files(app.config['UPLOAD_FOLDER'])
    
    if error:
        return redirect(url_for('index', error=error))
    
    return redirect(url_for('results', filename=result['output_filename'], stats=result))

@app.route('/results')
def results():
    import datetime
    filename = request.args.get('filename')
    stats = request.args.get('stats')
    
    if not filename:
        return redirect(url_for('index'))
    
    return render_template('results.html', filename=filename, now=datetime.datetime.now())

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(
        os.path.join(app.config['OUTPUT_FOLDER'], filename),
        as_attachment=True,
        download_name=filename
    )

if __name__ == '__main__':
    port = int(os.getenv('PORT', '5001'))
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)
