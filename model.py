from torch import nn
class FallDetectionModel(nn.Module):
    def __init__(self, input_size, lstm_hidden_size):
        super(FallDetectionModel, self).__init__()
        self.fc1 = nn.Linear(input_size, lstm_hidden_size)
        self.relu = nn.ReLU()
        self.lstm = nn.LSTM(
            input_size=lstm_hidden_size,
            hidden_size=lstm_hidden_size,
            num_layers=1,
            batch_first=True
        )
        self.fc2 = nn.Linear(lstm_hidden_size, 1)

    def forward(self, x):
        residual = self.relu(self.fc1(x))
        _, (h_n, _) = self.lstm(residual)
        lstm_out = h_n[-1, :, :]
        skip_connection = residual[:, -1, :]
        combined = lstm_out + skip_connection
        output = self.fc2(combined)
        return output.squeeze(1)

    def predict_activity(data_window, model, scaler, device):
        """
        对单个数据窗口进行预处理和预测。

        Args:
            data_window (np.ndarray): 形状为 (WINDOW_SIZE, INPUT_FEATURES) 的原始传感器数据。
            model (nn.Module): 已加载的PyTorch模型。
            scaler (StandardScaler): 已加载的Scikit-learn scaler。
            device (str): "cuda" or "cpu".

        Returns:
            tuple: (预测结果字符串, 跌倒概率)
        """
        if data_window.shape != (WINDOW_SIZE, INPUT_FEATURES):
            raise ValueError(f"输入数据形状错误！应为 ({WINDOW_SIZE}, {INPUT_FEATURES}), 但得到 {data_window.shape}")

        # 1. 预处理数据
        # 使用加载的 scaler 进行标准化
        # scaled_data = scaler.transform(data_window)

        # 转换为 PyTorch Tensor
        tensor_data = torch.tensor(data_window, dtype=torch.float32)

        # 添加 Batch 维度 (模型需要 [batch, seq_len, features] 格式)
        # 形状变为 [1, WINDOW_SIZE, INPUT_FEATURES]
        tensor_data = tensor_data.unsqueeze(0).to(device)

        # 2. 执行预测
        # 将模型设置为评估模式
        model.eval()

        # 使用 no_grad 避免计算梯度，加速推理
        with torch.no_grad():
            output_logit = model(tensor_data)

            # 将模型的 logit 输出通过 sigmoid 转换为概率
            probability = torch.sigmoid(output_logit).item()

        # 3. 解释结果
        # 使用 0.5 作为阈值来判断
        if probability > 0.5:
            return "1", probability
        else:
            return "0", probability