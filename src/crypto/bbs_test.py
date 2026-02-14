# 假设使用基于 BLS12-381 的库
from bbs import Bbs

# 1. 初始化消息列表
messages = ["Name: Alice", "Age: 25", "Country: China"]

# 2. 生成密钥对
pk, sk = Bbs.generate_keys()

# 3. 签署多条消息
signature = Bbs.sign(sk, pk, messages)

# 4. 选择性披露：只证明我满 25 岁，隐藏姓名和国家
# 生成一个 Proof (零知识证明)，而不是直接发送原签名
revealed_indices = [1] 
proof = Bbs.create_proof(pk, signature, messages, revealed_indices)

# 5. 验证者只需要 Proof 和公开的部分信息
is_valid = Bbs.verify_proof(pk, proof, ["Age: 25"], revealed_indices)
print(f"验证结果: {is_valid}")