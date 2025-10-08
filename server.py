from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)  # 启用CORS支持

@app.route('/api/forward', methods=['POST'])
def forward_request():
    try:
        # 获取前端发送的数据
        data = request.get_json()
        
        # 提取API密钥和目标URL
        api_key = data.pop('api_key', None)
        target_url = data.pop('target_url', None)
        
        if not api_key or not target_url:
            return jsonify({'error': 'Missing api_key or target_url'}), 400
        
        # 设置火山方舟API的请求头
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        
        print(f"转发请求到: {target_url}")
        print(f"请求数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        # 使用 ep-20251005193442-stc97 模型，移除不支持的参数
        model = data.get('model', 'ep-20251005193442-stc97')
        data['model'] = model
        
        # 移除不支持的参数
        if 'stream' in data:
            del data['stream']
        if 'sequential_image_generation' in data:
            del data['sequential_image_generation']
        
        # 确保使用正确的参数格式
        if 'size' in data and data['size'] == '2K':
            data['size'] = '1024x1024'
        
        print(f"使用模型: {model}")
        print(f"最终请求数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        # 转发请求到火山方舟API
        response = requests.post(
            target_url,
            headers=headers,
            json=data,
            timeout=60
        )
        
        print(f"模型 {model} 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            print(f"模型 {model} 调用成功！")
        else:
            try:
                error_data = response.json()
                print(f"模型 {model} 错误: {error_data}")
            except:
                print(f"模型 {model} 错误文本: {response.text}")
        
        # 返回响应
        if response.status_code == 200:
            print(f"最终成功模型: {data['model']}")
            return jsonify(response.json())
        else:
            try:
                error_data = response.json()
                print(f"API错误详情: {error_data}")
                return jsonify(error_data), response.status_code
            except:
                error_data = {'error': response.text}
                print(f"API错误文本: {response.text}")
                return jsonify(error_data), response.status_code
            
    except requests.exceptions.Timeout:
        return jsonify({'error': 'API请求超时'}), 408
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'请求失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

if __name__ == '__main__':
    print("启动API转发服务器...")
    print("服务器地址: http://localhost:8000")
    print("API端点: http://localhost:8000/api/forward")
    app.run(host='0.0.0.0', port=8000, debug=True)
