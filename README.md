<h1>CRATER DETECTION SYSTEM</h1>

<h3>Abstract</h3>

In planetary exploration, crater detection is vital for robotic navigation, geological history research, and terrain analysis. This study enhances crater detection accuracy by modifying the YOLOv9 deep learning model through the addition of Enhanced Channel-Aware Attention (ECAA) layers, stochastic transformers, a Precision-Optimized Feature Pyramid Network (FPN), and a custom loss function. To enable adaptation to different planetary surfaces, the model was initially trained on a publicly available lunar crater dataset before being fine-tuned on a combined dataset including craters from the Moon, Mars, and Mercury. Results show that the modified YOLOv9 outperforms standard models, detecting craters of varying sizes and visibility with improved precision and recall. This approach provides an efficient and scalable method for planetary mapping and space exploration by enhancing crater detection accuracy across diverse celestial bodies. Future work aims to further refine the model and explore its implementation for real-time crater detection on spacecraft and planetary rovers to enable more autonomous surface analysis in upcoming missions. 

 .

<h3>METRICES</h3>

Precision: 0.9457<br>
Recall:    0.9071<br>
F1-Score:  0.9260<br>
F2-Score:  0.9146<br>

<h3>RECOMENDED PYTHON VERSION</h3>
3.9.13

<h3>TESTING</h3>

![output](https://github.com/user-attachments/assets/4d193ece-89b7-4f7d-878a-0a600b62c5ef)
