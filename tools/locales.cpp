#include <QtCore/private/qlocale_p.h>
#include <QLocale>
#include <QFile>
#include <cstdio>
// name on stdin -> properties
int main() {
    QFile in; in.open(stdin, QIODevice::ReadOnly);
    while (!in.atEnd()) {
        const QString name = QString::fromUtf8(in.readLine()).trimmed();
        if (name.isEmpty()) continue;
        QLocale l(name);
        const QLocaleData *d = QLocalePrivate::get(l)->m_data;
        auto g = d->groupSizes();
        printf("%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%d,%d,%d\t%d\n", qPrintable(name), qPrintable(l.name()+"/"+QLocale::scriptToCode(l.script())),
            qPrintable(l.decimalPoint()), qPrintable(l.groupSeparator()), qPrintable(l.negativeSign()), qPrintable(l.positiveSign()),
            qPrintable(l.exponential()), qPrintable(l.zeroDigit()), g.first, g.higher, g.least, int(l.script()==QLocale::CyrillicScript));
    }
}
