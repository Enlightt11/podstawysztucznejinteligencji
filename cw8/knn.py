"""
Program:
- pobiera trzy zbiory danych,
- dzieli je losowo na 60% treningowych i 40% testowych,
- normalizuje cechy do [0, 1] (parametry liczone tylko na treningu),
- implementuje kNN samodzielnie,
- porównuje odległość euklidesową i Manhattan,
- sprawdza kilka wartości k,
- wypisuje wyniki i tworzy raport_knn.pdf.
"""

import numpy as np
from sklearn.datasets import load_iris, load_wine, load_breast_cancer
from sklearn.model_selection import train_test_split
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

K_VALUES = [1, 3, 5, 7, 9]
METRICS = ["euklidesowa", "Manhattan"]

def normalize_train_test(X_train, X_test):
    """Min-max: każda cecha zostaje przeskalowana do zakresu [0, 1]."""
    minimum = X_train.min(axis=0)
    maximum = X_train.max(axis=0)
    zakres = maximum - minimum
    zakres[zakres == 0] = 1  # zabezpieczenie przed dzieleniem przez zero

    X_train_norm = (X_train - minimum) / zakres
    X_test_norm = (X_test - minimum) / zakres
    return X_train_norm, X_test_norm

def distance(a, b, metric):
    """Oblicza odległość między dwoma punktami."""
    if metric == "euklidesowa":
        return np.sqrt(np.sum((a - b) ** 2))
    if metric == "Manhattan":
        return np.sum(np.abs(a - b))
    raise ValueError("Nieznana metryka")

def predict_one(x, X_train, y_train, k, metric, excluded_index=None):
    """Przewiduje klasę jednego punktu na podstawie k sąsiadów."""
    distances = []

    for i in range(len(X_train)):
        if i == excluded_index:
            continue
        d = distance(x, X_train[i], metric)
        distances.append((d, y_train[i]))

    distances.sort(key=lambda item: item[0])
    neighbors = [label for _, label in distances[:k]]

    # Wybieramy klasę występującą najczęściej wśród sąsiadów.
    labels, counts = np.unique(neighbors, return_counts=True)
    return labels[np.argmax(counts)]

def predict(X, X_train, y_train, k, metric, leave_one_out=False):
    predictions = []
    for i, x in enumerate(X):
        excluded = i if leave_one_out else None
        predictions.append(
            predict_one(x, X_train, y_train, k, metric, excluded)
        )
    return np.array(predictions)

def accuracy(y_true, y_pred):
    return 100 * np.mean(y_true == y_pred)

def main():
    datasets = {
        "Iris": load_iris(),
        "Wine": load_wine(),
        "Breast Cancer": load_breast_cancer(),
    }

    results = []

    for dataset_name, dataset in datasets.items():
        X = dataset.data.astype(float)
        y = dataset.target.astype(int)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.40, random_state=42, stratify=y
        )

        X_train, X_test = normalize_train_test(X_train, X_test)

        print("\\n" + "=" * 70)
        print(f"ZBIÓR: {dataset_name}")
        print(f"Trening: {len(X_train)} próbek | Test: {len(X_test)} próbek")
        print("-" * 70)
        print(f"{'Metryka':<15} {'k':<5} {'Trening (LOO)':<18} {'Test':<12}")

        for metric in METRICS:
            for k in K_VALUES:
                # LOO: podczas oceny próbki treningowej pomijamy ją samą.
                train_pred = predict(
                    X_train, X_train, y_train, k, metric,
                    leave_one_out=True
                )
                test_pred = predict(
                    X_test, X_train, y_train, k, metric
                )

                train_acc = accuracy(y_train, train_pred)
                test_acc = accuracy(y_test, test_pred)

                results.append(
                    (dataset_name, metric, k, train_acc, test_acc)
                )
                print(f"{metric:<15} {k:<5} {train_acc:>6.2f}%"
                      f"             {test_acc:>6.2f}%")

    # Utworzenie prostego raportu PDF.
    doc = SimpleDocTemplate("raport_knn.pdf", pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Klasyfikacja metoda k najblizszych sasiadow (kNN)",
                  styles["Title"]),
        Spacer(1, 12),
        Paragraph(
            "W kazdym zbiorze dane podzielono losowo na 60% treningowych "
            "i 40% testowych. Zastosowano normalizacje min-max do [0, 1]. "
            "Porownano metryke euklidesowa i Manhattan dla k = 1, 3, 5, 7, 9.",
            styles["BodyText"]
        ),
        Spacer(1, 12),
        Paragraph(
            "Skutecznosc treningowa jest liczona metoda leave-one-out: "
            "podczas przewidywania klasy danej probki treningowej probka "
            "ta jest wylaczana z listy sasiadow. Dzieki temu nie oceniamy "
            "modelu na podstawie porownania probki z sama soba.",
            styles["BodyText"]
        ),
        Spacer(1, 16),
    ]

    for dataset_name in datasets:
        story.append(Paragraph(dataset_name, styles["Heading2"]))
        data = [["Metryka", "k", "Trening (LOO)", "Test"]]
        for name, metric, k, train_acc, test_acc in results:
            if name == dataset_name:
                data.append([
                    metric, str(k), f"{train_acc:.2f}%", f"{test_acc:.2f}%"
                ])

        table = Table(data, colWidths=[125, 35, 115, 80])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#34495e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#eef2f5")]),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story.extend([table, Spacer(1, 18)])

    story.extend([
        Paragraph("Wnioski", styles["Heading2"]),
        Paragraph(
            "Wyniki pokazuja, jak na skutecznosc kNN wplywaja wybor "
            "wartosci k oraz metryki odleglości. Nie ma jednej wartosci k, "
            "ktora musi byc najlepsza dla kazdego zbioru. Normalizacja jest "
            "wazna, ponieważ kNN porównuje odleglosci miedzy probkami. "
            "Wyniki mogą sie nieznacznie zmienic po zmianie podzialu danych.",
            styles["BodyText"]
        )
    ])

    doc.build(story)
    print("\\nZapisano raport: raport_knn.pdf")

if __name__ == "__main__":
    main()
