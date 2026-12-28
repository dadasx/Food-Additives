package com.foodadditiveguide.app

import android.os.Looper
import androidx.lifecycle.SavedStateHandle
import androidx.test.core.app.ApplicationProvider
import com.foodadditiveguide.app.domain.Filters
import com.foodadditiveguide.app.domain.Problem
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import java.time.Duration

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class QueryStateTest {
    @Test fun latestRequestAndSavedFilters() {
        val app = ApplicationProvider.getApplicationContext<GuideApp>()
        val saved = SavedStateHandle()
        val vm = GuideViewModel(app.container,saved)
        vm.search("甲")
        val loop = shadowOf(Looper.getMainLooper())
        loop.idleFor(Duration.ofMillis(210))
        vm.search("Sodium")
        vm.search("乙".repeat(129),Filters(2,"other"))
        loop.idleFor(Duration.ofMillis(250))
        repeat(150) {
            if (vm.state.value.phase == Phase.Loading) {
                Thread.sleep(20)
                loop.idleFor(Duration.ofMillis(50))
            }
        }
        assertEquals(vm.state.value.toString(),Problem.TOO_LONG,vm.state.value.hits.problem)
        val restored = GuideViewModel(app.container,saved)
        assertEquals(Filters(2,"other"),restored.state.value.request.filters)
        assertEquals("乙".repeat(129),restored.state.value.request.query)
    }
}
