// re4hd - ReXGlue Recompiled Project

#include <rex/app/title_app.h>

#include "generated/default/re4hd_init.h"

class Re4hdApp : public rex::app::TitleApp {
 public:
  Re4hdApp() : TitleApp("re4hd", kPPCImageConfig) {}
};

REX_TITLE_APP(Re4hdApp)
