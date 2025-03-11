![output](https://github.com/user-attachments/assets/a7456e74-8859-45a4-aab0-f9bb078b8c07)<h1>CRATER DETECTION SYSTEM</h1>

<h3>Abstract</h3>

Crater detection plays a vital role in planetary exploration, remote sensing, and geological studies. This project presents an enhanced crater detection framework based on a modified YOLOv9 model, designed to improve accuracy and robustness in identifying craters of varying sizes and complexities. The modifications to the base YOLOv9 architecture include the integration of five self-attention layers and five stochastic transformer modules to enhance feature extraction and spatial understanding. Additionally, a precision-optimized Feature Pyramid Network (FPN) is employed to refine multi-scale detection, and a custom loss function is designed to improve localization and classification accuracy. The model is trained and evaluated on a custom crater dataset, demonstrating superior performance in terms of mean Average Precision (mAP) and recall compared to conventional object detection approaches. The proposed method offers a reliable and efficient solution for automated crater detection in planetary imaging and remote sensing applications.

<h3>Metrics</h3>

Precision: 0.9457<br>
Recall:    0.9071<br>
F1-Score:  0.9260<br>
F2-Score:  0.9146<br>

<h3>Testing</h3>
![output](https://github.com/user-attachments/assets/81141d14-0a4e-40eb-991e-c89e07dc879a)


