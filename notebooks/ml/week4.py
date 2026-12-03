import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve
from pyspark.sql import functions as F
from pyspark.ml.functions import vector_to_array


def describe_n(df, n_fields, input_col='features', output_str='feat_{0}'):
    """
    Extrae los 'n_fields' elementos de un vector/array nativo de PySpark 
    y calcula el resumen estadístico de forma distribuida dentro de Spark 
    antes de enviarlo a Pandas.
    """
    # 1. Convertimos la columna Vector a Array nativo
    df_arr = df.withColumn("_arr", vector_to_array(F.col(input_col)))
    
    # 2. Generamos la lista de expresiones en una sola consulta
    exprs = [F.col("_arr")[i].alias(output_str.format(i)) for i in range(n_fields)]
    
    # 3. Calculamos summary() distribuido en Spark y descargamos solo el resumen (~8 filas)
    return df_arr.select(*exprs).summary().toPandas()


def confussion_matrix(pred_df, label_col='label', pred_col='prediction'):
    """
    Calcula la matriz de confusión de forma segura sin fallar 
    si alguna combinación (ej. FP o FN) no existe en la recolección.
    """
    counts = pred_df.groupBy(F.col(label_col).alias('lbl'), F.col(pred_col).alias('pred')).count().collect()
    
    cm_dict = {(int(row['lbl']), int(row['pred'])): row['count'] for row in counts}
    
    TN = cm_dict.get((0, 0), 0)
    FP = cm_dict.get((0, 1), 0)
    FN = cm_dict.get((1, 0), 0)
    TP = cm_dict.get((1, 1), 0)

    N = TN + FP + TP + FN

    Sens = Recall = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    Esp = TN / (TN + FP) if (TN + FP) > 0 else 0.0
    Precision = TP / (TP + FP) if (TP + FP) > 0 else 0.0
    Prev = (TP + FN) / N if N > 0 else 0.0
    Acc = (TP + TN) / N if N > 0 else 0.0

    print('Recall / Sensitivity / TPR = ', Sens)
    print('Specificity = 1 - FPR     = ', Esp)
    print('Precision                 = ', Precision)
    print('Prevalence                = ', Prev)
    print('Accuracy                  = ', Acc)
    
    return pred_df.groupBy(label_col, pred_col).count().sort(label_col, pred_col)


def ROC_curve(pred_df, label_col='label', prob_col='probability', sample_size=0.1):
    """
    Extrae la probabilidad de la clase positiva (índice 1) desde el Vector 
    de PySpark ML antes de pasarlo a scikit-learn.
    """
    df_prob = pred_df.sample(False, sample_size) \
                     .withColumn("_prob_pos", vector_to_array(F.col(prob_col))[1]) \
                     .select(label_col, "_prob_pos") \
                     .toPandas()

    fpr, tpr, _ = roc_curve(df_prob[label_col], df_prob["_prob_pos"])

    plt.plot(fpr, tpr, label='ROC')
    plt.plot([0, 1], [0, 1], color='navy', linestyle='--')
    plt.xlabel('FPR')
    plt.ylabel('TPR')
    plt.title('Curva ROC')
    plt.show()