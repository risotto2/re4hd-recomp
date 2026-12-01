#include <mutex>

#include <rex/kernel/object/kernel_thread.h>
#include <rex/kernel/thread_registry.h>
#include <rex/kernel/thread_state.h>
#include <rex/kernel/title_runtime.h>

#include "generated/default/re4hd_funcs.h"

namespace {
std::mutex suspend_mutex;
}

// Both the main thread and the title worker can suspend another thread here.
// Order cross-thread suspends so both callers cannot enter SuspendThread together.
REX_DETOUR(sub_8258D680, u32, (u32 handle)) {
  auto thread = rex::kernel::GetCurrent().GetThreadRegistry().FindByHandle(handle);
  if (!thread || rex::kernel::KernelThread::IsInThread(thread.GetThread())) {
    return original(handle);
  }

  std::lock_guard lock(suspend_mutex);
  return original(handle);
}

// The title invokes its thread callbacks under a guest critical section. A
// suspended owner can prevent a newly created worker from announcing startup.
REX_DETOUR(sub_825944C0, void, (u32 reason)) {
  std::lock_guard lock(suspend_mutex);
  original(reason);
}
