#include <mutex>

#include <rex/kernel/object/kernel_thread.h>
#include <rex/kernel/thread_registry.h>
#include <rex/kernel/thread_state.h>
#include <rex/kernel/title_runtime.h>

#include "generated/default/re4hd_funcs.h"

// Both the main thread and the title worker can suspend another thread here.
// Order cross-thread suspends so both callers cannot enter SuspendThread together.
REX_DETOUR(sub_8258D680, u32, (u32 handle)) {
  auto thread = rex::kernel::GetCurrent().GetThreadRegistry().FindByHandle(handle);
  if (!thread || rex::kernel::KernelThread::IsInThread(thread.GetThread())) {
    return original(handle);
  }

  static std::mutex suspend_mutex;
  std::lock_guard lock(suspend_mutex);
  return original(handle);
}
