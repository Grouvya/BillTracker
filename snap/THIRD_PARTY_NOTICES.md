# BillTracker Snap licensing and source information

BillTracker's own source code is licensed under the MIT license. The MIT
license is included as `LICENSE` in this directory. The main application
script and the Snap build manifest are also included in this directory. The
project repository and its revision history are available at
https://github.com/Grouvya/BillTracker.

The Snap includes third-party software under other licenses. In particular:

- PyQt6 is distributed under GPL-3.0-only. Its license text and package
  metadata are included in its `*.dist-info` directory under the Snap's
  `lib/python*/site-packages` directory. PyQt source releases are available at
  https://pypi.org/project/PyQt6/#files.
- The bundled PyQt6-Qt6 package identifies its Qt libraries as LGPL version 3.
  Its license and metadata are included in its `*.dist-info` directory. Qt
  source releases are available at https://download.qt.io/official_releases/qt/.

Other Python packages include license information in their `*.dist-info`
directories. Consult each package's metadata for its exact version and terms.
This notice does not replace the licenses included with those packages.
The links above identify upstream source locations; they do not establish that
the complete corresponding source and installation information for this
particular Snap have been verified.
