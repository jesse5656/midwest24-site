import 'package:flutter_test/flutter_test.dart';
import 'package:midwest24_core_mobile/services/catalog.dart';

void main() {
  test('governed seed contains the core destinations', () {
    final names = coreApps.map((app) => app.name).toSet();
    expect(names, containsAll(['Coaching', 'Curriculum', 'Drive', 'Photos', 'Board', 'Diagrams', 'Notes', 'Manual']));
    expect(coreApps.singleWhere((app) => app.name == 'Midwest24 Core Admin').ownerOnly, isTrue);
  });
}
