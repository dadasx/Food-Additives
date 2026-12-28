package com.foodadditiveguide.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.foodadditiveguide.app.data.Seed
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class SeedTest {
    @Test fun bundledCatalog() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val name = "instrumentation-${System.nanoTime()}.db"
        try {
            val room = Seed.open(context, name)
            try {
                val db = room.openHelper.writableDatabase
                Seed.validate(db)
                check(db.query("SELECT id FROM additive LIMIT 1").use { it.moveToFirst() })
            } finally { room.close() }
        } finally { context.deleteDatabase(name) }
    }
}
