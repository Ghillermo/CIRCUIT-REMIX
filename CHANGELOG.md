# CHANGELOG

## Alpha 0.17 (2026-12-01) — vista de macros global, limitador de voces, caja negra y más de CIRCUIT-HACKS (experimental)

> ⚠️ **Experimental: necesita pulirse.** Lo nuevo se ha comprobado en emulación (el código del aparato ejecutado sobre un volcado de su memoria, y los DSP en un emulador); en el aparato solo se ha comprobado que arranca con tarjeta y que se instala. **Haz una copia de la tarjeta SD.** Si no arranca: **Sample Rec + Samples + Note** al encender e instala Alpha 0.10 o el firmware oficial.

**Español.** **Alpha 0.17** (marca `A0.17`) y **Alpha 0.17S** (marca `A0.17S`: sin la copia de proyectos, el borrado de packs, la copia de samples, el sonido del proyecto en la tarjeta, los patches del pack ni los carriles extra de automatización). Parten de Alpha 0.16. Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **Vista de macros global** (mantén Mixer y pulsa Patterns): un knob mueve a la vez el mismo knob, el nivel o los envíos de las pistas que elijas en los pads (se guarda con el proyecto). **Página 2** (Octave ▲): una rejilla en la que el knob n mueve el paso bajo, el panorama, el slope o la distorsión de la pista n.
- **Limitador de voces:** cuando el procesador de sonido se queda sin tiempo (muchas voces FM o VA a 2×), apaga con un fundido corto una voz ya soltada en lugar de romperse el sonido.
- **Caja negra:** si el aparato se cuelga o falla, se reinicia solo y guarda un registro; Save parpadea en rojo hasta que lo leas con la app (**Caja negra…**).
- **Restaurar el patrón:** Clear + Duplicate dos veces en una vista de pista = el patrón como está guardado en la tarjeta.
- **Clear + botón de pista** = el sonido del motor (VA, FM, granular) como se cargó o guardó el proyecto.
- **De Sample Rec al loop de una pista:** Duplicate + botón de pista en Sample Rec elige la pista; al acabar de grabar, su patrón toca la toma.
- **Solo en el Mixer:** pad 16 mantenido + pads de pista.
- **Escuchar patches:** mantener un patch o un starter de la lista lo toca (un patch FM, a los ≈ 120 ms).
- **Pista de efectos:** Clear + paso vacío = un paso de silencio; Digitiser mantenido: K4 lanzamiento al delay, K5 envolvente de su cantidad. **Pista PGM-seq** (selector, pad 22): sus notas salen como Program Change.
- **Teclado Jankó** en el editor de escala (pad 8); **una nota de un teclado MIDI entra en el paso mantenido**.
- Clear + pad de página en el menú = sus knobs por defecto; Duplicate + knob = asignar un carril sin grabar; Shift + pad 25 en FX = bypass del filtro master; en el modo cue el clic del metrónomo va solo a la derecha.
- Página FM: **pad 8 mantenido = los 56 algoritmos**, **Shift + pad 8 = los 24 instrumentos**.
- El arpegiador de samples toca a tiempo los golpes entre micropasos y sigue con la pista silenciada; los acordes suenan más fuertes; el pliegue del waveshaper de Stock+ tiene menos aliasing en notas agudas.
- Arreglos: la cadena de patrones podía saltar a un patrón que no existe; la pregunta de borrar un pack se veía en otras vistas; la vista Velocity / de probabilidad no pinta fuera de sus pads con un valor imposible.

**English.** **Alpha 0.17** (marker `A0.17`) and **Alpha 0.17S** (marker `A0.17S`: without the project copy, the pack delete, the sample copy, the project's sound on the card, the pack's patches or the extra automation lanes). They build on Alpha 0.16. Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** What's new has been checked in emulation (the device's code run on a dump of its memory, and the DSPs in an emulator); on the device only booting with a card and installing have been checked. **Back up your SD card.** If it does not start: **Sample Rec + Samples + Note** at power-on and install Alpha 0.10 or the official firmware.

What's new:
- **Global macro view** (hold Mixer and press Patterns): one knob moves at once the same knob, the level or the sends of the tracks you pick on the pads (saved with the project). **Page 2** (Octave ▲): a grid where knob n moves track n's low-pass, pan, slope or distortion.
- **Voice limiter:** when the sound processor runs out of time (many FM voices or VA at 2×), it fades out a released voice instead of the sound breaking up.
- **Black box:** if the device hangs or faults, it restarts by itself and keeps a record; Save flashes red until you read it with the app (**Black box…**).
- **Restore the pattern:** Clear + Duplicate twice in a track view = the pattern as it is saved on the card.
- **Clear + track button** = the engine's sound (VA, FM, granular) as the project was loaded or saved.
- **From Sample Rec to a track's loop:** Duplicate + track button in Sample Rec picks the track; when the recording ends, its pattern plays the take.
- **Mixer solo:** pad 16 held + track pads.
- **Patch preview:** holding a patch or a starter in the list plays it (an FM patch after ≈ 120 ms).
- **FX track:** Clear + an empty step = a silent step; a held Digitiser: K4 delay throw, K5 an envelope of its amount. **PGM-seq track** (selector, pad 22): its notes go out as Program Change.
- **Jankó keyboard** in the scale editor (pad 8); **a note from a MIDI keyboard goes into the held step**.
- Clear + a page pad in the menu = its knobs to default; Duplicate + knob = assign a lane without recording; Shift + pad 25 in FX = master filter bypass; in cue mode the metronome's click plays only on the right.
- FM page: **pad 8 held = the 56 algorithms**, **Shift + pad 8 = the 24 instruments**.
- The sample arpeggiator plays on time the hits between micro steps and keeps going on a muted track; chords sound louder; Stock+'s waveshaper fold has less aliasing on high notes.
- Fixes: the pattern chain could jump to a pattern that does not exist; the pack delete question showed in other views; the Velocity / probability views no longer paint past their pads with an impossible value.

## Alpha 0.16 (2026-11-20) — arreglos de datos, mapa del FM, sub y ruido, knob hold (experimental)

> ⚠️ **Experimental: necesita pulirse.** Lo nuevo se ha comprobado en emulación (el código del aparato ejecutado sobre un volcado de su memoria, y los DSP en un emulador), aún no en el aparato. **Haz una copia de la tarjeta SD.** Si no arranca: **Sample Rec + Samples + Note** al encender e instala Alpha 0.10 o el firmware oficial.

**Español.** **Alpha 0.16** (marca `A0.16`) y **Alpha 0.16S** (marca `A0.16S`: sin la copia de proyectos, el borrado de packs, la copia de samples, el sonido del proyecto en la tarjeta, los patches del pack ni los carriles extra de automatización). Parten de Alpha 0.15. Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

**Arreglos importantes (afectan a Alpha 0.12-0.15):**
- **Cargar un proyecto ya no estropea lo guardado.** Al cargar un proyecto o cambiar de pack, Alpha 0.12-0.15 escribían el sonido de los sintes / FM del proyecto que se dejaba encima del guardado del que se cargaba: lo guardado con un proyecto se perdía al cargarlo desde otro. Ahora solo escribe Save.
- **La pista de efectos ya no se pierde al guardar o borrar la escena 1** (Alpha 0.13-0.15).
- La entrada de línea con gate ya no suena al doble entre notas; el looper no se queda con sueltas de pad de otras vistas; la nota del modo GM se calla aunque salgas de Setup; Clear + escena devuelve también la escena al modo normal; la vista de probabilidad no pinta fuera de sus pads con un valor imposible.

Novedades:
- **Mapa del algoritmo FM** (página FM, pad 7, como CIRCUIT-HACKS): los caminos de operadores en los pads, color por la ratio; Shift + operador lo calla; **un operador mantenido + otro enlaza / desenlaza: algoritmo propio**, guardado con el patch y el proyecto. La lista de algoritmos pasa a **Shift + pad 7**, y el **pad 24** cierra la página.
- **Sub y ruido en OSC 1** del VA (con OSC 2 en reposo): K5 sub, K6 ruido, K8 LFO → sub, y con Shift la envolvente → sub / ruido y el LFO → ruido.
- **Carriles extra de automatización:** grabar un knob sin carril libre toma uno propio (un valor por paso, en línea recta entre pasos), hasta 92, guardados con el proyecto en el banco de patches del pack. Las páginas del sinte VA se graban también fuera de la pista 3.
- **Knob hold** (Setup, pad 23): un knob que giras sigue moviendo lo suyo aunque cambies de vista a mitad del giro.
- **Ganancia de la entrada** (Advanced Setup, K3): 0 a +24 dB.
- **Duplicate + hueco vacío** en la lista de patches del pack = guardar ahí al momento.
- **Sin Easy Start** (el modo de almacenamiento USB del original): deja sitio en la memoria; el aparato sigue siendo un dispositivo MIDI USB.
- Más memoria libre (los programas del DSP con otro compresor) y una tarea de luces más ligera.

**English.** **Alpha 0.16** (marker `A0.16`) and **Alpha 0.16S** (marker `A0.16S`: without the project copy, the pack delete, the sample copy, the project's sound on the card, the pack's patches or the extra automation lanes). They build on Alpha 0.15. Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** What's new has been checked in emulation (the device's code run on a dump of its memory, and the DSPs in an emulator), not yet on the device. **Back up your SD card.** If it does not start: **Sample Rec + Samples + Note** at power-on and install Alpha 0.10 or the official firmware.

**Important fixes (they affect Alpha 0.12-0.15):**
- **Loading a project no longer spoils what was saved.** On a project load or a pack change, Alpha 0.12-0.15 wrote the synth / FM sound of the project being left over the saved one of the project being loaded: what was saved with a project was lost when loading it from another. Now only Save writes it.
- **The FX track is no longer lost when scene 1 is saved or cleared** (Alpha 0.13-0.15).
- The gated line input no longer plays twice as loud between notes; the looper no longer keeps pad releases from other views; the GM mode's note stops even if you leave Setup; Clear + scene also puts the scene back in the normal mode; the probability view no longer paints past its pads with an impossible value.

What's new:
- **FM algorithm map** (FM page, pad 7, as CIRCUIT-HACKS): the operators' paths on the pads, coloured by ratio; Shift + operator mutes it; **one operator held + another links / unlinks: a custom algorithm**, saved with the patch and the project. The algorithm list moves to **Shift + pad 7**, and **pad 24** closes the page.
- **Sub and noise on the VA's OSC 1** (with OSC 2 at rest): K5 sub, K6 noise, K8 LFO → sub, and with Shift the envelope → sub / noise and the LFO → noise.
- **Extra automation lanes:** recording a knob with no free lane takes one of its own (one value a step, a straight line between steps), up to 92, saved with the project in the pack's patch bank. The VA synth pages now record off track 3 too.
- **Knob hold** (Setup, pad 23): a knob you turn keeps moving its own parameter even if you change view halfway through.
- **Input gain** (Advanced Setup, K3): 0 to +24 dB.
- **Duplicate + an empty slot** in the pack's patch list = save there at once.
- **No Easy Start** (the original's USB mass storage mode): it frees memory; the device is still a USB MIDI device.
- More free memory (the DSP programs with another compressor) and a lighter LED task.

## Alpha 0.15 (2026-11-13) — los lanzamientos del Grid FX como los tipos del original (experimental)

> ⚠️ **Experimental: necesita pulirse.** Lo nuevo se ha comprobado en emulación (el código del aparato ejecutado sobre un volcado de su memoria), aún no en el aparato. **Haz una copia de la tarjeta SD.** Si no arranca: **Sample Rec + Samples + Note** al encender e instala Alpha 0.10 o el firmware oficial.

**Español.** **Alpha 0.15** (marca `A0.15`) y **Alpha 0.15S** (marca `A0.15S`: sin la copia de proyectos, el borrado de packs, la copia de samples, el sonido del proyecto en la tarjeta ni los patches del pack). Parten de Alpha 0.14. Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades (vista Grid FX, Shift + Mixer):
- **Lanzamientos guardados en un pad:** con el **pad 15** (el modo de asignar del original), un hueco cambiado a delay throw o reverb throw con K2 se guarda **con su nivel**. En Alpha 0.14 se guardaba a 0 y no hacía nada al pulsarlo.
- **K1 / K3 en un lanzamiento mantenido:** K1 = el nivel de los envíos, K3 = la realimentación del delay / el decay de la reverb, al momento mientras suena; encendidos en su color (melocotón / crema), el brillo = el valor. Con el pad 15, se guardan en el hueco.
- **Orden de K2:** Beat Repeat, Reverser, Gater, Auto-Filter, Phaser, Vinyl, **Digitiser**, delay throw, reverb throw (Digitiser, del original, va ahora tras Vinyl).

**English.** **Alpha 0.15** (marker `A0.15`) and **Alpha 0.15S** (marker `A0.15S`: without the project copy, the pack delete, the sample copy, the project's sound on the card or the pack's patches). They build on Alpha 0.14. Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** What's new has been checked in emulation (the device's code run on a dump of its memory), not yet on the device. **Back up your SD card.** If it does not start: **Sample Rec + Samples + Note** at power-on and install Alpha 0.10 or the official firmware.

What's new (Grid FX view, Shift + Mixer):
- **Throws saved on a pad:** with **pad 15** (the original's assign mode), a slot turned into delay throw or reverb throw with K2 is saved **with its level**. In Alpha 0.14 it was saved at 0 and did nothing when pressed.
- **K1 / K3 on a held throw:** K1 = the sends' level, K3 = the delay's feedback / the reverb's decay, live while it plays; lit in its colour (peach / cream), brightness = value. With pad 15 they are saved on the slot.
- **K2's order:** Beat Repeat, Reverser, Gater, Auto-Filter, Phaser, Vinyl, **Digitiser**, delay throw, reverb throw (Digitiser, the original's, now comes after Vinyl).

## Alpha 0.14 (2026-11-11) — el knob de tipo del Grid FX con los lanzamientos (experimental)

> ⚠️ **Experimental: necesita pulirse.** Lo nuevo se ha comprobado en emulación (el código del aparato ejecutado sobre un volcado de su memoria), aún no en el aparato. **Haz una copia de la tarjeta SD.** Si no arranca: **Sample Rec + Samples + Note** al encender e instala Alpha 0.10 o el firmware oficial.

**Español.** **Alpha 0.14** (marca `A0.14`) y **Alpha 0.14S** (marca `A0.14S`: sin la copia de proyectos, el borrado de packs, la copia de samples, el sonido del proyecto en la tarjeta ni los patches del pack). Parten de Alpha 0.13. Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **El knob de tipo del Grid FX** (vista Grid FX, Shift + Mixer: hueco mantenido + **K2**, el del original) cambia el efecto mientras se mantiene el hueco entre Beat Repeat, Reverser, Gater, **Auto-Filter**, **Digitiser**, Phaser y Vinyl (Auto-Filter y Digitiser ya estaban: el pack de fábrica no los pone en ningún pad), y **ahora sigue tras Vinyl a delay throw y reverb throw**. Al soltar, el hueco vuelve a su tipo guardado, como en el original.
- **Sin Shift + K1** (el tipo guardado del hueco en Alpha 0.13): el knob de tipo es solo K2.
- **Arreglo:** un hueco de lanzamiento que la vista Grid FX ya conocía como tal no hacía nada al pulsarlo.

**English.** **Alpha 0.14** (marker `A0.14`) and **Alpha 0.14S** (marker `A0.14S`: without the project copy, the pack delete, the sample copy, the project's sound on the card or the pack's patches). They build on Alpha 0.13. Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** What's new has been checked in emulation (the device's code run on a dump of its memory), not yet on the device. **Back up your SD card.** If it does not start: **Sample Rec + Samples + Note** at power-on and install Alpha 0.10 or the official firmware.

What's new:
- **The Grid FX type knob** (Grid FX view, Shift + Mixer: slot held + **K2**, the original's) changes the effect while the slot is held through Beat Repeat, Reverser, Gater, **Auto-Filter**, **Digitiser**, Phaser and Vinyl (Auto-Filter and Digitiser were already there: the factory pack puts them on no pad), and **now goes on past Vinyl to delay throw and reverb throw**. Let go, the slot is back to its saved type, as in the original.
- **No Shift + K1** (the slot's saved type in Alpha 0.13): the type knob is K2 only.
- **Fix:** a throw slot the Grid FX view already knew as one did nothing when pressed.

## Alpha 0.13 (2026-11-11) — secuenciador de efectos, looper, Pattern Mutate, patches del pack (experimental)

> ⚠️ **Experimental: necesita pulirse.** El secuenciador de efectos, los envíos al Grid FX y el looper se han probado en el aparato; el resto de lo nuevo, sobre todo en emulación (el código del aparato ejecutado sobre un volcado de su memoria, y los DSP en un emulador). Puede haber fallos, ruidos o cuelgues. **Haz una copia de la tarjeta SD.** Si no arranca: **Sample Rec + Samples + Note** al encender e instala Alpha 0.10 o el firmware oficial.

**Español.** **Alpha 0.13** (marca `A0.13`) y **Alpha 0.13S** (marca `A0.13S`: sin la copia de proyectos, el borrado de packs, la copia de samples, el sonido del proyecto en la tarjeta ni los patches del pack). Parten de Alpha 0.12. Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **Secuenciador de efectos** (Sample mode, selector, pad 21): una pista toca los 16 huecos del Grid FX en lugar de samples; cada paso enciende el efecto de su sample mientras dura su nota; mantener un paso lo enciende hasta soltarlo; Octave ▼ / ▲ + paso = un efecto al azar / repetir el último. Sus **K1-K8** deciden cuánto de cada pista pasa por el Grid FX. Dos tipos nuevos de Grid FX: **delay throw** y **reverb throw**.
- **Looper / sampler en vivo** en la vista Grid FX (Shift + Mixer): el pad 9 graba la entrada de línea y el pad 10 remuestrea la mezcla, mientras se mantienen o N compases (½, 1, 2 o 4: Shift + K8), con armado al compás siguiente; los pads 11-14 tocan los 4 loops una vez, en bucle mientras se mantienen o a tempo (Shift), con overdub.
- **Pattern Mutate** (Shift + Duplicate en Patterns o Mixer), diseño de **[mefisme](https://github.com/mefisme)** (Rhythm Plus, MIT): cada pista elegida toca una lista de patrones al azar hecha de su cadena, con su página de ajustes.
- **Patches del pack** (Sample mode, pad 8 mantenido): 64 patches de VA, FM y granular por pack, guardar, cargar, intercambiar y copiar entre packs; **starters** por motor (pad de motor mantenido); Clear + pista / Clear + knob vuelven al patch cargado.
- **El VA:** OSC 2 como relación armónica de OSC 1 (como CIRCUIT-HACKS), **sobremuestreo 2×** por pista (Sample mode, pad 4) y arreglado el FM / RING de OSC 2.
- **Matriz de modulación:** todos los parámetros (salvo los operadores FM) como destinos.
- Los operadores FM en el menú de pista; el menú fijo no se cierra al elegir una página; colores de los motores de CIRCUIT-HACKS; los knobs del modo GM enseñan su nota; la vista Grid FX vuelve a enseñar en fuerte los huecos fijados con el pad 16.
- Más memoria libre: los programas del DSP van empaquetados y algunas tablas en la memoria rápida del procesador.
- Para el sinte, sus tablas viven ahora en la memoria de datos del DSP (el arranque del DSP las respeta).

**English.** **Alpha 0.13** (marker `A0.13`) and **Alpha 0.13S** (marker `A0.13S`: without the project copy, the pack delete, the sample copy, the project's sound on the card or the pack's patches). They build on Alpha 0.12. Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** The FX sequencer, the Grid FX sends and the looper have been tried on the device; the rest of what's new mostly in emulation (the device's code run on a dump of its memory, and the DSPs in an emulator). There may be bugs, noises or hangs. **Back up your SD card.** If it does not start: **Sample Rec + Samples + Note** at power-on and install Alpha 0.10 or the official firmware.

What's new:
- **FX sequencer** (Sample mode, selector, pad 21): a track plays the 16 Grid FX slots instead of samples; each step turns its sample's effect on for its note's length; holding a step turns it on until you let go; Octave ▼ / ▲ + step = a random effect / repeat the last one. Its **K1-K8** set how much of each track goes through the Grid FX. Two new Grid FX types: **delay throw** and **reverb throw**.
- **Looper / live sampler** in the Grid FX view (Shift + Mixer): pad 9 records the line input and pad 10 resamples the mix, while held or N bars (½, 1, 2 or 4: Shift + K8), armed to the next bar; pads 11-14 play the 4 loops once, looping while held or at the tempo (Shift), with overdub.
- **Pattern Mutate** (Shift + Duplicate in Patterns or Mixer), designed by **[mefisme](https://github.com/mefisme)** (Rhythm Plus, MIT): each chosen track plays a random list of patterns made from its chain, with its settings page.
- **Pack patches** (Sample mode, pad 8 held): 64 VA, FM and granular patches per pack, save, load, swap and copy between packs; **starters** per engine (engine pad held); Clear + track / Clear + knob go back to the loaded patch.
- **The VA:** OSC 2 as a harmonic ratio of OSC 1 (as CIRCUIT-HACKS), per-track **2× oversampling** (Sample mode, pad 4) and OSC 2's FM / RING fixed.
- **Modulation matrix:** every parameter (but the FM's operators) as a destination.
- The FM's operators in the track menu; the sticky menu stays open when you pick a page; CIRCUIT-HACKS' engine colours; the GM mode's knobs show their note; the Grid FX view shows the slots latched with pad 16 bright again.
- More free memory: the DSP programs are packed and some tables live in the processor's fast memory.
- The synth's tables now live in the DSP's data memory (the DSP's start-up keeps them).

## Alpha 0.12 (2026-11-07) — FM de 8 operadores, VA, motores en Sample mode, modos de voz (experimental)

> ⚠️ **Experimental: necesita pulirse. Sin probar en el aparato:** todo lo nuevo se ha comprobado en emulación (el código del aparato ejecutado sobre un volcado de su memoria, y los DSP en un emulador). Puede haber fallos, ruidos o cuelgues. **Haz una copia de la tarjeta SD.** Si no arranca: **Sample Rec + Samples + Note** al encender e instala Alpha 0.10 o el firmware oficial.

**Español.** **Alpha 0.12** (marca `A0.12`) y **Alpha 0.12S** (marca `A0.12S`: sin la copia de proyectos, el borrado de packs, la copia de samples ni el sonido del proyecto en la tarjeta). Parten de Alpha 0.10 (no llevan los módulos de Arrhythmia). Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **Motores en Sample mode** (pad 8 = el selector): en la fila 3, sample, solo entrada, entrada → VCA / VCF / FX, VA, granular y FM, con sus opciones en su columna. El menú de pista queda solo para las vistas.
- **El menú de pista como la fila 1 de CIRCUIT-HACKS:** 1 Secuenciables (Shift: No secuenciables), 2 la página del sonido, 3 OSC 2 / la envolvente de pitch del FM, 4 **Filtro / VCA**, 5 **Envolvente + LFO**, 6 Matriz; 9 stock, 10 Stock+, 16 Project init.
- **El VA de CIRCUIT-HACKS** (sustituye al sinte anterior): dos osciladores con morph, forma, supersaw, FM, ring, sync y modos bit a bit, en las páginas **OSC 1 / OSC 2**, con envolvente → tono / forma / morph / FM / ring / mezcla.
- **FM de 8 operadores** de CIRCUIT-HACKS (envolventes del DX7, 56 algoritmos, 24 instrumentos) con su página en Sample mode.
- **Modos de voz** de CIRCUIT-HACKS (pad 16 de Sample mode): retrigger, legato, glide, cuatro unísonos y poly; glide y desafinación en K1 / K2. **Polifonía** de hasta 4 voces de sinte, con un tope que protege el DSP.
- **Latch** en la vista Note (Shift + tecla): un acorde que sigue a cada nota. La escala propia pasa a Shift + Note en la vista Note ampliada.
- **El sonido de cada proyecto en la tarjeta:** el FM, los modos de voz y los valores nuevos del VA viajan con el proyecto (en el banco de patches del pack).
- **De-click de los redisparos** (pad 19 de Sample mode, el del de-clicker), en cualquier modo y en reverse.
- Los knobs bipolares, más claros a la izquierda; cada zona de un knob en su color.
- Para que quepa todo, el código del DSP va empaquetado; el instalador lo empaqueta a partir de tu firmware oficial.

**English.** **Alpha 0.12** (marker `A0.12`) and **Alpha 0.12S** (marker `A0.12S`: without the project copy, the pack delete, the sample copy or the project's sound on the card). They build on Alpha 0.10 (no Arrhythmia modules). Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement. Not tested on the device:** everything new has been checked in emulation (the device's code run on a dump of its memory, and the DSPs in an emulator). There may be bugs, noises or hangs. **Back up your SD card.** If it does not start: **Sample Rec + Samples + Note** at power-on and install Alpha 0.10 or the official firmware.

What's new:
- **Engines in Sample mode** (pad 8 = the selector): on row 3, sample, input only, input → VCA / VCF / FX, VA, granular and FM, with their options in their column. The track menu is left for the views.
- **The track menu as CIRCUIT-HACKS' row 1:** 1 Sequenceable (Shift: Non-sequenceable), 2 the sound's page, 3 OSC 2 / the FM's pitch envelope, 4 **Filter / VCA**, 5 **Envelope + LFO**, 6 Matrix; 9 stock, 10 Stock+, 16 Project init.
- **CIRCUIT-HACKS' VA** (replaces the earlier synth): two oscillators with morph, shape, supersaw, FM, ring, sync and bitwise modes, on the **OSC 1 / OSC 2** pages, with envelope → pitch / shape / morph / FM / ring / mix.
- **CIRCUIT-HACKS' 8-operator FM** (DX7 envelopes, 56 algorithms, 24 instruments) with its page in Sample mode.
- **CIRCUIT-HACKS' voice modes** (Sample mode pad 16): retrigger, legato, glide, four unisons and poly; glide and detune on K1 / K2. **Polyphony** of up to 4 synth voices, with a cap that protects the DSP.
- **Latch** in the Note view (Shift + key): a chord that follows every note. The own scale moves to Shift + Note in the expanded Note view.
- **Each project's sound on the card:** the FM, the voice modes and the VA's new values travel with the project (in the pack's patch bank).
- **Retrigger de-click** (Sample mode pad 19, the de-clicker's), in any mode and in reverse.
- Bipolar knobs lighter to the left; each zone of a knob in its own colour.
- To fit it all, the DSP code is packed; the installer packs it from your official firmware.

## Alpha 0.10 (2026-11-04) — sin los módulos de Arrhythmia (experimental)

**Español.** **Alpha 0.10** (marca `A0.10`) y **Alpha 0.10S** (marca `A0.10S`) son **Alpha 0.11 / 0.11S sin los módulos de Arrhythmia**: lo mismo (el arreglo del bucle de arranque de 0.09, la matriz de modulación, los carriles con destino propio, el carril extra y las rampas, los modificadores del arpegio, el Nudge de tramo, guardar al parar, la curva de velocity, el «1 de n» en las cadenas, el destello de las pistas), sin el código que ejecuta módulos. Para quien no quiera ese código en el aparato. Arranca en frío y tras reiniciar. Experimental: **haz una copia de la tarjeta SD.** Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

**English.** **Alpha 0.10** (marker `A0.10`) and **Alpha 0.10S** (marker `A0.10S`) are **Alpha 0.11 / 0.11S without Arrhythmia's modules**: the same (the fix for 0.09's boot loop, the modulation matrix, lanes with their own destination, the extra lane and ramps, arpeggio modifiers, range Nudge, save on stop, the velocity curve, 1-in-n in chains, the track flash) without the code that runs modules. For anyone who would rather not have that code on the device. It boots cold and after a restart. Experimental: **back up your SD card.** Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

## Alpha 0.11 (2026-11-04) — Arrhythmia modules proof of concept (experimental)

> ⚠️ **Experimental: necesita pulirse.** Alpha 0.11 arranca en frío y tras reiniciar en el aparato, y los módulos de Arrhythmia se han probado en él; el resto de lo nuevo se ha comprobado sobre todo en emulación (el código del aparato ejecutado sobre un volcado de su memoria). Puede haber fallos, ruidos o cuelgues. **Haz una copia de la tarjeta SD.** (Lo mismo sin los módulos: Alpha 0.10 / 0.10S.)

**Español.** Dos versiones nuevas: **Alpha 0.11** (marca `A0.11`) y **Alpha 0.11S** (marca `A0.11S`: sin la copia de proyectos, el borrado de packs ni la copia de samples). Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **Arreglado el bucle de arranque de Alpha 0.09:** la foto de Project init se tomaba al arrancar, antes de que existieran las pistas, y leía la basura del encendido. Ahora espera a que el aparato haya arrancado.
- **Matriz de modulación** (menú de pista, pad 6, cualquier pista): 8 fuentes por pista hacia 32 destinos (los knobs del original, Stock+ y la página del sonido, con su capa Shift).
- **Secuenciables** (menú, pad 7): los 8 carriles de automatización con un destino propio; un knob de Stock+, Granular o Sinte grabado con Record toma un carril libre. **No secuenciables** (menú, pad 16): 8 knobs que nunca se graban.
- **Carril extra:** una novena automatización por pista, un valor por paso. **Rampas:** en la vista de automatización, un paso amarillo mantenido + otro paso = la línea recta entre los dos.
- **Modificadores del arpegio** (Pattern Settings, Shift, arpegiador encendido, pads 1-16): octavas, groove y reinicio.
- **Nudge de tramo:** el pad 26 de Pattern Settings mueve el tramo elegido; con Shift, hacia delante.
- **Guardar al parar** (Advanced Setup, pad 24): con la marcha en curso, Save espera a parar. **Curva de velocity** (Advanced Setup, K1).
- **1 de n en las cadenas:** un paso «cada n pasadas» cuenta las pasadas de su patrón aunque la cadena cambie de patrón, suena en la última de las n y ya no corta la nota anterior cuando no le toca.
- **Destello de las pistas:** con Shift, el botón de cada pista en blanco cuando suena.
- Más realimentación en el FX hacia una entrada; el pad 8 del menú devuelve también Stock+, el granular o el sinte y la Envolvente a sus valores; Duplicate + pista deja al día los knobs de la pista de destino.
- **Módulos de [Arrhythmia](https://github.com/llcoolkm/arrhythmia) (prueba de concepto):** Circuit Remix ejecuta los módulos `.mod` de Arrhythmia (de llcoolkm, licencia MIT), con código propio para su interfaz: el mismo fichero sirve en los dos firmwares. Se suben por USB desde la app de la tarjeta (**Módulos (prueba de concepto)…**); **Shift + Sample Rec** los para; se pierden al apagar. Los módulos son de Arrhythmia y no están aquí: [sus releases](https://github.com/llcoolkm/arrhythmia/releases). Usa solo módulos en los que confíes.

**App de la tarjeta** (`tools/rm_sd_app.html`):
- **Renombrar** packs y samples: cambia solo el nombre tras el prefijo `NN_` y rechaza lo que rompería los datos (vacío, demasiado largo, caracteres que la tarjeta no admite, espacio o punto en un extremo, el mismo nombre que otro fichero).
- **Módulos (prueba de concepto)…:** subir, comprobar (cabecera, CRC y lectura de vuelta), arrancar y parar un módulo de Arrhythmia, con su estado. Solo con Alpha 0.11 / 0.11S.

**English.** Two new versions: **Alpha 0.11** (marker `A0.11`) and **Alpha 0.11S** (marker `A0.11S`: without the project copy, the pack delete or the sample copy). Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** Alpha 0.11 boots cold and after a restart on the device, and Arrhythmia's modules were tried on it; the rest of what's new has mostly been checked in emulation (the device's code run on a dump of its memory). There may be bugs, noises or hangs. **Back up your SD card.** (The same without the modules: Alpha 0.10 / 0.10S.)

What's new:
- **Alpha 0.09's boot loop fixed:** the Project init snapshot was taken during start-up, before the tracks existed, and read power-on garbage. It now waits until the device has started.
- **Modulation matrix** (track menu, pad 6, any track): 8 sources per track to 32 destinations (the original's knobs, Stock+ and the sound's page, with its Shift layer).
- **Sequenceable** (menu, pad 7): the 8 automation lanes with their own destination; a Stock+, Granular or Synth knob recorded with Record takes a free lane. **Non-sequenceable** (menu, pad 16): 8 knobs that are never recorded.
- **Extra lane:** a ninth automation per track, one value per step. **Ramps:** in the automation view, a yellow step held + another step = the straight line between the two.
- **Arpeggio modifiers** (Pattern Settings, Shift, arpeggiator on, pads 1-16): octaves, groove and restart.
- **Range Nudge:** Pattern Settings pad 26 moves the chosen range; with Shift, forwards.
- **Save on stop** (Advanced Setup, pad 24): while playing, Save waits for the stop. **Velocity curve** (Advanced Setup, K1).
- **1-in-n in chains:** an "every n passes" step counts its own pattern's passes even when the chain changes pattern, plays on the last of the n and no longer cuts the previous note when it is not its turn.
- **Track flash:** with Shift, each track's button flashes white when it plays.
- More feedback for an FX into an input; menu pad 8 also resets Stock+, the granular or synth and the Envelope; Duplicate + track brings the destination track's knobs up to date.
- **[Arrhythmia](https://github.com/llcoolkm/arrhythmia) modules (proof of concept):** Circuit Remix runs Arrhythmia's `.mod` modules (by llcoolkm, MIT licence) with its own code for their interface: the same file works on both firmwares. Upload them over USB from the card app (**Modules (proof of concept)…**); **Shift + Sample Rec** stops them; they are lost at power-off. The modules are Arrhythmia's and are not here: [its releases](https://github.com/llcoolkm/arrhythmia/releases). Only use modules you trust.

**Card app** (`tools/rm_sd_app.html`):
- **Rename** packs and samples: only the name after the `NN_` prefix changes, and anything that would break the data is refused (empty, too long, characters the card does not allow, a space or dot at either end, the same name as another file).
- **Modules (proof of concept)…:** upload, check (header, CRC and read-back), start and stop an Arrhythmia module, with its status. Only with Alpha 0.11 / 0.11S.

## App de la tarjeta (2026-11-02)

**Español.** `tools/rm_sd_app.html`: la app de la tarjeta de CIRCUIT-HACKS, para el Circuit Rhythm: packs, los 128 samples con escucha y patrones de las ocho pistas con editor, desde la microSD o por USB; exportar, snapshot y restaurar. Sin instalación (Chrome o Edge). Comprobada en emulación contra el firmware 5706 y Alpha 0.09; aún no en un aparato real. Instrucciones en el README.

**English.** `tools/rm_sd_app.html`: CIRCUIT-HACKS' card app, for the Circuit Rhythm: packs, all 128 samples with listening and the patterns of the eight tracks with an editor, from the microSD card or over USB; export, snapshot and restore. No installation (Chrome or Edge). Checked in emulation against firmware 5706 and Alpha 0.09; not yet on a real device. Instructions in the README.

## Alpha 0.09 (2026-10-29) — experimental

> ⛔ **Alpha 0.09 / 0.09S: posiblemente defectuosas.** En el aparato, Alpha 0.09 entra en un bucle de arranque al encenderla (se reinicia sin parar); 0.09S comparte su código y no se ha probado. **Alpha 0.08 (y 0.08S) es la última versión que funciona:** arranca en frío y tras reiniciar. Si instalaste 0.09 y no arranca: mantén **Sample Rec + Samples + Note** al encender e instala Alpha 0.08 o el firmware oficial.

> ⛔ **Alpha 0.09 / 0.09S: potentially flawed.** On the device, Alpha 0.09 boot-loops when switched on (it keeps restarting); 0.09S shares its code and has not been tested. **Alpha 0.08 (and 0.08S) is the last working version:** it boots cold and after a restart. If you installed 0.09 and it does not start: hold **Sample Rec + Samples + Note** while switching on and install Alpha 0.08 or the official firmware.

> ⚠️ **Experimental: necesita pulirse.** Todo lo nuevo se ha comprobado solo en emulación (el código del aparato ejecutado sobre un volcado de su memoria). Puede haber fallos, ruidos o cuelgues: para tocar en serio, sigue con **Alpha 0.03** (sigue en el instalador). **Haz una copia de la tarjeta SD.**

**Español.** Dos versiones nuevas: **Alpha 0.09** (marca `A0.09`) y **Alpha 0.09S** (marca `A0.09S`: sin la copia de proyectos, el borrado de packs ni la copia de samples). Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **Automatización (la de CIRCUIT-HACKS):**
  - **Velocity + Shift:** los pasos con automatización de knobs en amarillo, los marcados en rojo.
  - **Shift + paso amarillo = escucharlo:** sus valores a los knobs y al sonido (los knobs en amarillo); al soltar Shift, todo vuelve.
  - **Velocity otra vez** = esa vista fija, sin mantener Shift (un toque escucha un paso amarillo o marca otro); otra vez, o salir de la vista, la quita.
  - **Clear + paso** en Velocity borra la automatización de knobs de ese paso (las notas se quedan).
  - **Un paso marcado** devuelve los parámetros a **Project init** (como se cargó o guardó el proyecto), no a donde estaba el knob.
  - **Snapshot:** en la vista de pista, Record mantenido + un paso guarda ahí los knobs movidos; el pad se ve amarillo mientras lo mantienes.
  - **Menú de pista, pad 8 (rojo):** la voz de la pista vuelve a Project init.
- **Los modos de la pista, en Sample mode** (Samples dos veces): pads 5-8 = sample / granular / sinte / entrada de línea, 14 = enlace estéreo, 15 / 16 = la fuente y el gate de la entrada. El menú de pista se queda con las páginas.
- **El FX hacia una entrada:** una pista de entrada que toma el retorno de la reverb o del delay lo saca del master (suena solo por la pista), y su envío a ese mismo efecto llega a la mitad: la realimentación se queda contenida. El envío al otro efecto, entero.
- **Enlace estéreo con desviaciones:** los K1-K8 de la segunda pista suman o restan a los de la primera (centro = igual; azul acero); su sample mantiene la distancia con el de la primera (por defecto, el siguiente); sus propios pasos también suenan. Los proyectos con enlace de Alpha 0.04-0.08 cargan como sonaban.
- **Inicio y longitud del original** (página stock, K2 / K3) en el granular (el inicio mueve la posición, la longitud estrecha la zona) y en el sinte (**morph** continuo entre formas de onda y **unísono** de dos voces por oscilador).
- **Sin parpadeos:** el botón de la pista ya no parpadea en las páginas Stock+, Granular, Sinte y Envolvente (encendía también el botón Samples).

**English.** Two new builds: **Alpha 0.09** (marker `A0.09`) and **Alpha 0.09S** (marker `A0.09S`: no project copy, pack delete or sample copy). Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** Everything new has only been checked in emulation (the device's code run on a dump of its memory). Expect bugs, noises or hangs: for serious playing, stay on **Alpha 0.03** (still in the installer). **Back up the SD card.**

What's new:
- **Automation (CIRCUIT-HACKS'):**
  - **Velocity + Shift:** steps with knob automation in yellow, the marked ones in red.
  - **Shift + a yellow step = listen to it:** its values to the knobs and the sound (the knobs in yellow); let go of Shift and everything goes back.
  - **Velocity again** = that view latched, without holding Shift (a tap listens to a yellow step or marks another); again, or leaving the view, removes it.
  - **Clear + step** in Velocity erases that step's knob automation (the notes stay).
  - **A marked step** brings the parameters back to **Project init** (as the project was loaded or saved), not to where the knob was.
  - **Snapshot:** in the track view, Record held + a step stores the moved knobs there; the pad shows yellow while you hold it.
  - **Track menu, pad 8 (red):** the track's voice back to Project init.
- **The track's modes, in Sample mode** (Samples twice): pads 5-8 = sample / granular / synth / line input, 14 = stereo link, 15 / 16 = the input's source and gate. The track menu keeps the pages.
- **An FX into an input:** an input track that takes the reverb or delay return takes it off the master (it only sounds through the track), and its send into that same effect is halved: the feedback stays contained. The send into the other effect, whole.
- **Stereo link with offsets:** the second track's K1-K8 add to or subtract from the first one's (centre = the same; steel blue); its sample keeps its distance from the first one's (by default, the next); its own steps play too. Linked projects from Alpha 0.04-0.08 load as they sounded.
- **The original's start and length** (stock page, K2 / K3) on the granular (the start moves the position, the length narrows the zone) and on the synth (a smooth **morph** between waveforms and a two-voice **unison** per oscillator).
- **No more blinking:** the track's button no longer blinks on the Stock+, Granular, Synth and Envelope pages (it also lit the Samples button).

## Alpha 0.08 (2026-10-29) — experimental

> ✅ **La última versión que funciona** (arranca en frío y tras reiniciar). / **The last working version** (boots cold and after a restart).

> ⚠️ **Experimental: necesita pulirse.** La cuenta atrás con el reloj se probó en el aparato sobre Alpha 0.04 (A0.04F, de mefisme); sobre lo de ahora solo se ha comprobado en emulación, como casi todo lo de Alpha 0.04-0.07. Puede haber fallos, ruidos o cuelgues: para tocar en serio, sigue con **Alpha 0.03** (sigue en el instalador). **Haz una copia de la tarjeta SD.**

**Español.** Dos versiones nuevas: **Alpha 0.08** (marca `A0.08`) y **Alpha 0.08S** (marca `A0.08S`: sin la copia de proyectos, el borrado de packs ni la copia de samples). Lo nuevo es la contribución de **mefisme** (pull request 7, sus A0.04F / A04FS), llevada a lo de ahora. Todo en el [manual](docs/MANUAL.md#transporte) ([ilustrado](docs/manual/index.html)).

Novedades:
- **La cuenta atrás sigue el reloj de la música:** el tempo del proyecto, o el reloj MIDI externo como esclavo. Antes la contaba la tarea de los LEDs: clics de 0 a 10 ms tarde.
- **El 1 a tiempo:** Play entra al empezar la cuenta y el arranque del reloj espera hasta el 1, así el trabajo de Play se hace durante la cuenta.
- **Durante la cuenta** no se graba nada y el LED de Play se ve parado; Record destella en rojo en cada clic.
- **Esclavo:** el primer clic cae en el compás siguiente del maestro si se conoce su posición (Start o Song Position).
- **Metrónomo visual:** con el nivel del clic a 0 (K5 de Tempo / Swing), Clear destella en naranja en cada clic y en cada tiempo.
- **Carga de pasos más rápida al pulsar Play** (el mismo resultado con la cuarta parte de las llamadas).
- **Luz de error:** Clear parpadea en rojo si estas funciones no pueden funcionar con el firmware que encuentran (no debería verse nunca).
- Shift + Play (la cuenta y seguir) y Play durante la cuenta (la cancela) siguen igual.
- **Entrada de línea:** en el menú de pista, el pad 15 con las entradas como fuente (sin FX) se ve ámbar tenue; los retornos de reverb y delay, como antes.

**English.** Two new builds: **Alpha 0.08** (marker `A0.08`) and **Alpha 0.08S** (marker `A0.08S`: no project copy, pack delete or sample copy). What's new is **mefisme**'s contribution (pull request 7, their A0.04F / A04FS), brought onto the current line. Everything is in the [manual](docs/MANUAL_EN.md#transporte) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** The count-in on the clock was tested on the device on Alpha 0.04 (mefisme's A0.04F); on the current line it has only been checked in emulation, like most of Alpha 0.04-0.07. Expect bugs, noises or hangs: for serious playing, stay on **Alpha 0.03** (still in the installer). **Back up the SD card.**

What's new:
- **The count-in follows the music's clock:** the project's tempo, or the external MIDI clock as a slave. Before, the LED task timed it: clicks 0 to 10 ms late.
- **The 1 on time:** Play goes through at the start of the count and the clock's start waits until the 1, so Play's work runs during the count.
- **During the count** nothing records and the Play LED shows stopped; Record flashes red on each click.
- **Slave:** the first click comes on the master's next bar when its position is known (Start or Song Position).
- **Visual metronome:** with the click's level at 0 (Tempo / Swing K5), Clear flashes orange on each click and each beat.
- **Faster step load on Play** (the same result with a quarter of the calls).
- **Error light:** Clear blinks red if these features cannot run on the firmware they find (it should never show).
- Shift + Play (the count, then carry on) and Play during the count (cancels it) work as before.
- **Line input:** on the track menu, pad 15 with the inputs as the source (no FX) shows dim amber; the reverb and delay returns as before.

## Alpha 0.07 (2026-10-28) — experimental

> ⚠️ **Experimental: necesita pulirse.** Stock+ en el granular y el sinte solo se ha comprobado en emulación, como casi todo lo de Alpha 0.04-0.06. Puede haber fallos, ruidos o cuelgues: para tocar en serio, sigue con **Alpha 0.03** (sigue en el instalador). **Haz una copia de la tarjeta SD.**

**Español.** Dos versiones nuevas: **Alpha 0.07** (marca `A0.07`) y **Alpha 0.07S** (marca `A0.07S`: sin la copia de proyectos, el borrado de packs ni la copia de samples). Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **Stock+ para todos los sonidos:** la página Stock+ (menú de pista, pad 2) también en una pista **granular** o con **sinte**:
  - envolvente y LFO de tono sobre el tono de cada grano nuevo / de los osciladores del sinte;
  - ring mod, pitch follow y el tipo de filtro (24 dB, comb) sobre su sonido;
  - **K7 = waveshaper:** cantidad (ganancia ×1-×16; en bitcrush, los bits); **Shift + K7 = su tipo:** suave (dorado), duro (rojo anaranjado), plegado (turquesa), bitcrush (lima);
  - **K8 = LFO** de la posición de los granos (granular) o de la cantidad de FM (sinte); Shift + K8, su profundidad;
  - el waveshaper se guarda con el proyecto y lo llevan Clear + botón de pista y Duplicate.
- **El knob de distorsión de la pista** (página stock) ahora también suena en el granular y el sinte, con la misma curva que en un sample.
- En una pista granular o con sinte la voz de sample, que no suena, ya no gasta Stock+.

**English.** Two new builds: **Alpha 0.07** (marker `A0.07`) and **Alpha 0.07S** (marker `A0.07S`: no project copy, pack delete or sample copy). Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** Stock+ on the granular and the synth has only been checked in emulation, like most of Alpha 0.04-0.06. Expect bugs, noises or hangs: for serious playing, stay on **Alpha 0.03** (still in the installer). **Back up the SD card.**

What's new:
- **Stock+ for every sound:** the Stock+ page (track menu, pad 2) on **granular** and **synth** tracks too:
  - the pitch envelope and LFO on each new grain's pitch / the synth's oscillators;
  - ring mod, pitch follow and the filter type (24 dB, comb) on their sound;
  - **K7 = waveshaper:** amount (gain x1-x16; for bitcrush, the bits); **Shift + K7 = its type:** soft (gold), hard (red-orange), fold (teal), bitcrush (lime);
  - **K8 = an LFO** on the grains' position (granular) or the FM amount (synth); Shift + K8, its depth;
  - the waveshaper is saved with the project and goes along with Clear + track button and Duplicate.
- **The track's distortion knob** (stock page) now also works on the granular and the synth, with the same curve as on a sample.
- On a granular or synth track the unheard sample voice no longer spends Stock+.

## Alpha 0.06 (2026-10-28) — experimental

> ⚠️ **Experimental: necesita pulirse.** La envolvente y la entrada desde los retornos de FX solo se han comprobado en emulación, como casi todo lo de Alpha 0.04 / 0.05. Puede haber fallos, ruidos o cuelgues: para tocar en serio, sigue con **Alpha 0.03** (sigue en el instalador). **Haz una copia de la tarjeta SD.**

**Español.** Dos versiones nuevas: **Alpha 0.06** (marca `A0.06`) y **Alpha 0.06S** (marca `A0.06S`: sin la copia de proyectos, el borrado de packs ni la copia de samples). Todo en el [manual](docs/MANUAL.md) ([ilustrado](docs/manual/index.html)).

Novedades:
- **Envolvente por modo de reproducción** para el sinte y el granular, en una **página Envolvente** nueva (menú de pista, pad 5, rosa):
  - K1 inicio (el ataque), K2 longitud, K3 pendiente (desde el centro), K4 envolvente → paso bajo;
  - la longitud según el modo de la pista: **one-shot** = caída percusiva; **gated** = sostiene y suelta; **loop** = sostiene ese tiempo aunque la nota sea corta;
  - en el granular, con su gate encendido, la envolvente es el VCA;
  - se guarda con el proyecto.
- **Entrada de línea desde los retornos de FX:**
  - pad 15 del menú: las entradas (ámbar) → el retorno de reverb (crema) → el de delay (melocotón);
  - el gate (pad 14) ahora pasa además por el **filtro** de la pista (VCA y VCF).
- La foto que usa Clear + botón de pista vive ahora en la RAM: deja sitio en el proyecto para la envolvente.

**English.** Two new builds: **Alpha 0.06** (marker `A0.06`) and **Alpha 0.06S** (marker `A0.06S`: no project copy, pack delete or sample copy). Everything is in the [manual](docs/MANUAL_EN.md) ([illustrated](docs/manual/en.html)).

> ⚠️ **Experimental: needs refinement.** The envelope and the line input from the FX returns have only been checked in emulation, like most of Alpha 0.04 / 0.05. Expect bugs, noises or hangs: for serious playing, stay on **Alpha 0.03** (still in the installer). **Back up the SD card.**

What's new:
- **Envelope by play mode** for the synth and the granular, on a new **Envelope page** (track menu, pad 5, rose):
  - K1 start (the attack), K2 length, K3 slope (from the centre), K4 envelope → low-pass;
  - the length by the track's play mode: **one-shot** = a percussive decay; **gated** = holds and releases; **loop** = holds for that time even after a short note;
  - on the granular, with its gate on, the envelope is the VCA;
  - saved with the project.
- **Line input from the FX returns:**
  - menu pad 15: the inputs (amber) → the reverb return (cream) → the delay return (peach);
  - the gate (pad 14) now also goes through the track's **filter** (VCA and VCF).
- The snapshot Clear + track button uses now lives in RAM: it frees project space for the envelope.

## Alpha 0.05 (2026-10-28) — experimental

> ⚠️ **Experimental: necesita pulirse.** El sinte y la interfaz nueva solo se han comprobado en emulación, como casi todo lo de Alpha 0.04. Puede haber fallos, ruidos o cuelgues: para tocar en serio, sigue con **Alpha 0.03** (sigue en el instalador). **Haz una copia de la tarjeta SD.**

**Español.** Dos versiones nuevas: **Alpha 0.05** (marca `A0.05`) y **Alpha 0.05S** (marca `A0.05S`: sin la copia de proyectos, el borrado de packs ni la copia de samples). **Manual nuevo**, vista por vista, con un glosario de funciones: [texto](docs/MANUAL.md) o [ilustrado](docs/manual/index.html).

Novedades:
- **Sinte** (en el DSP del master), como sonido de cualquier pista, hasta 4 pistas:
  - dos osciladores (sierra, pulso, triángulo, seno) con sync, FM, SUB, ruido, glide y octava;
  - su página de knobs (menú de pista, pad 4);
  - los knobs del original de la pista (tono, envolvente, filtros, nivel, envíos…) actúan sobre él;
  - se guarda con el proyecto.
- **Interfaz nueva**, con reglas fijas (el manual: «El código de colores»):
  - cada página de knobs tiene su color: Stock+ azul cielo, Granular lila, Sinte menta, en sus knobs, en el botón de la pista y en su pad del menú;
  - **menú de pista:** las páginas en los pads 1-4 (stock, Stock+, Granular, Sinte), solo las del sonido de la pista; debajo, los conmutadores: 9 enlace estéreo, 11 granular, 12 sinte, 13 entrada de línea, 14 su gate. El sonido solo cambia con los conmutadores. **Cambia de sitio todo menos los pads 1-3**;
  - **un toque en el botón de la pista elegida deja el menú abierto** hasta que eliges algo o lo tocas otra vez; mantenerlo, solo mientras lo mantienes. Mantener un pad de página la muestra hasta soltar, como los botones de vista del original;
  - Stock+ K3 / K8, la mitad a tempo: ahora **más rápido hacia el extremo izquierdo** (8 compases junto al centro, 1/16T en el extremo). En proyectos de Alpha 0.04 suenan distinto;
  - apagado = el mismo color, tenue (Micro Step, Setup, Advanced Setup, el arpegiador); en Velocity con Shift, solo los pasos marcados en rojo y los demás como los dibuja la vista;
  - Sinte K1 / K2 en el color de su forma de onda; Stock+ K6 en colores propios por tipo de filtro; el gate del granular (Shift + K8) y el sync del sinte (Shift + K2) como conmutadores.

**English.** Two new builds: **Alpha 0.05** (marker `A0.05`) and **Alpha 0.05S** (marker `A0.05S`: no project copy, pack delete or sample copy). **A new manual**, view by view, with a glossary of functions: [text](docs/MANUAL_EN.md) or [illustrated](docs/manual/en.html).

> ⚠️ **Experimental: needs refinement.** The synth and the new interface have only been checked in emulation, like most of Alpha 0.04. Expect bugs, noises or hangs: for serious playing, stay on **Alpha 0.03** (still in the installer). **Back up the SD card.**

What's new:
- **Synth** (on the master DSP), as any track's sound, up to 4 tracks:
  - two oscillators (saw, pulse, triangle, sine) with sync, FM, SUB, noise, glide and octave;
  - its knob page (track menu, pad 4);
  - the track's original knobs (pitch, envelope, filters, level, sends…) act on it;
  - saved with the project.
- **New interface**, with fixed rules (the manual: "The colour code"):
  - each knob page has its colour: Stock+ sky blue, Granular lilac, Synth mint, on its knobs, the track's button and its menu pad;
  - **track menu:** the pages on pads 1-4 (stock, Stock+, Granular, Synth), only those of the track's sound; below, the toggles: 9 stereo link, 11 granular, 12 synth, 13 line input, 14 its gate. The sound only changes with the toggles. **Everything but pads 1-3 moves**;
  - **a tap on the selected track's button leaves the menu open** until you pick something or tap again; holding it, only while held. Holding a page pad shows it until you let go, like the original's view buttons;
  - Stock+ K3 / K8, the synced half: now **faster towards the left end** (8 bars by the centre, 1/16T at the end). Alpha 0.04 projects sound different;
  - off = the same colour, dim (Micro Step, Setup, Advanced Setup, the arpeggiator); in Velocity with Shift, only the marked steps in red and the others as the view draws them;
  - Synth K1 / K2 in their waveform's colour; Stock+ K6 in its own colours per filter type; the granular's gate (Shift + K8) and the synth's sync (Shift + K2) as toggles.

## Alpha 0.04 (2026-10-27) — experimental

> ⚠️ **Experimental: necesita pulirse.** Casi todo lo nuevo se ha comprobado solo en emulación. En el aparato se han probado el granular de una pista, el de-clicker y los loops cortos, la grabación estéreo, el arranque de la reproducción y el reloj al guardar un sample. Puede haber fallos, ruidos o cuelgues: para tocar en serio, sigue con **Alpha 0.03** (sigue en el instalador). **Haz una copia de la tarjeta SD.**

**Español.** Dos versiones nuevas: **Alpha 0.04** (marca `A0.04`) y **Alpha 0.04S** (marca `A0.04S`: sin la copia de proyectos, el borrado de packs ni la copia de samples). Todo en el [manual](docs/MANUAL.md).

Novedades:
- **Menú de pista:** mantén el botón de una pista y los pads 1-7 son un menú: página stock / Stock+ / Granular, el granular encendido / apagado, la entrada de línea y su gate, el enlace estéreo. Sustituye a pulsar otra vez el botón de la pista.
- **Granular** (el motor de CIRCUIT-HACKS, en el DSP del master):
  - página Granular en los knobs (tamaño, densidad, posición, scan, altura, dispersiones, ventana; con Shift: ajuste fino, apertura estéreo, zona, reverso, gate);
  - sigue la nota (vista Note, teclado, MIDI);
  - el filtro y la envolvente de la pista actúan sobre él;
  - **hasta 4 pistas granulares a la vez**, cada una con sus ajustes; se guarda con el proyecto.
- **Entrada de línea como sonido de una pista** (una pista: L + R; dos pistas: L y R), con gate por notas.
- **Enlace estéreo:** una pista y la siguiente suenan como un solo sonido estéreo (su sample a la izquierda, el siguiente a la derecha).
- **Sample Rec estéreo** (pad 24): L en el hueco elegido, R en el siguiente.
- **Loops:**
  - de-clicker por crossfade (pad 19 de Sample mode por pista; pad 23 de Sample Rec para todas; encendido por defecto);
  - los loops cortos suenan a su longitud (en el original se repetían cada ~128 muestras);
  - el scan (K8 de Stock+) mueve el inicio del loop en cada vuelta.
- **Stock+:** K3 (LFO de tono) y K8 (scan) desde el centro: centro = quieto, derecha = libre, izquierda = a tempo. En proyectos de Alpha 0.02 / 0.03 pueden sonar distinto.
- **Sample mode, pads 9 / 10:** ajustar el sample al patrón con stretch, sin cambiar el tono.
- **Mixer, modo cue** (página de panoramas, Shift + knob): la mezcla por la salida izquierda, el cue por la derecha.
- **Micro Step:** longitud fija (pad 31) y gate por pulsación (pad 32) al introducir pasos.
- **Vista Velocity, Shift + paso:** en ese paso, los parámetros automatizados vuelven a su knob.
- **Pattern Settings, Clear + pad 25:** borra las dinámicas y la mutación del patrón.
- **Setup:** modo General MIDI (pad 22, la nota de cada pista en K1-K8); Advanced Setup: teclado externo al arpegiador (pad 22) y fusión USB del DIN In (pad 23).

Arreglos del firmware original:
- La reproducción empieza antes (≈ 10 ms de Play al primer sonido; el original ≈ 18 ms) y las notas de un mismo paso suenan juntas.
- El reloj ya no tropieza al guardar un sample.
- Notas perdidas con muchas pistas en el mismo paso (la cola de disparos al DSP se llenaba).
- Los canales de Program Change y el modo del Thru (Merge / Filter) se guardan al apagar (sin comprobar en el aparato).

**English.** Two new builds: **Alpha 0.04** (marker `A0.04`) and **Alpha 0.04S** (marker `A0.04S`: no project copy, pack delete or sample copy). Everything is in the [manual](docs/MANUAL_EN.md).

> ⚠️ **Experimental: needs refinement.** Almost everything new has only been checked in emulation. On the device we tested the single-track granular, the de-clicker and short loops, stereo recording, the playback start and the clock while a sample is saved. Expect bugs, noises or hangs: for serious playing, stay on **Alpha 0.03** (still in the installer). **Back up the SD card.**

What's new:
- **Track menu:** hold a track's button and pads 1-7 become a menu: stock / Stock+ / Granular page, granular on / off, line input and its gate, stereo link. It replaces pressing the track's button again.
- **Granular** (the CIRCUIT-HACKS engine, on the master DSP):
  - a Granular knob page (size, density, position, scan, pitch, sprays, window; with Shift: fine control, stereo spread, zone, reverse, gate);
  - it follows the note (Note view, keyboard, MIDI);
  - the track's filter and envelope act on it;
  - **up to 4 granular tracks at once**, each with its own settings; saved with the project.
- **Line input as a track's sound** (one track: L + R; two tracks: L and R), with a note gate.
- **Stereo link:** a track and the next one play as one stereo sound (its sample on the left, the next one on the right).
- **Stereo Sample Rec** (pad 24): L into the chosen slot, R into the next one.
- **Loops:**
  - crossfade de-clicker (Sample mode pad 19 per track; Sample Rec pad 23 for all; on by default);
  - short loops play at their own length (the original repeated them every ~128 samples);
  - the scan (Stock+ K8) moves the loop's start on every pass.
- **Stock+:** K3 (pitch LFO) and K8 (scan) from the centre: centre = still, right = free, left = synced to the tempo. Projects from Alpha 0.02 / 0.03 may sound different.
- **Sample mode, pads 9 / 10:** fit the sample to the pattern with stretch, without changing pitch.
- **Mixer cue mode** (pan page, Shift + knob): the mix on the left output, the cue on the right.
- **Micro Step:** fixed length (pad 31) and gate by press (pad 32) when entering steps.
- **Velocity view, Shift + step:** on that step, automated parameters go back to their knob.
- **Pattern Settings, Clear + pad 25:** clears the pattern's dynamics and mutation.
- **Setup:** General MIDI mode (pad 22, each track's note on K1-K8); Advanced Setup: external keyboard into the arpeggiator (pad 22) and USB merge of DIN In (pad 23).

Fixes to the original firmware:
- Playback starts sooner (≈ 10 ms from Play to the first sound; the original ≈ 18 ms) and the notes of one step sound together.
- The clock no longer stumbles while a sample is saved.
- Lost notes with many tracks on the same step (the trigger queue to the DSP overflowed).
- The Program Change channels and the Thru mode (Merge / Filter) are kept after power-off (not yet checked on the device).

## Alpha 0.03 (2026-10-25)

**Español.** Dos versiones nuevas (las anteriores siguen en el instalador):
- **Alpha 0.03** (marca `A0.03`): Alpha 0.02 con el arreglo de abajo; las mismas funciones del [manual](docs/MANUAL.md).
- **Alpha 0.03S** (marca `A0.03S`): Alpha 0.03 sin la copia de proyectos, el borrado de packs ni la copia de samples; nada del mod crea, modifica ni borra ficheros en la tarjeta.

Arreglo:
- **La página Stock+ funciona desde el encendido.** En Alpha 0.01 / 0.02, recién encendido el aparato (no tras instalar), Stock+ podía no hacer nada durante unos minutos. La causa está en el firmware original: el DSP de las voces no inicializa al arrancar su palabra de configuración del puerto con el procesador principal, y con algunos valores de la memoria al encender ese puerto pasa a palabras de 16 bits mientras el procesador manda de 24; todo lo que Stock+ escribía se perdía hasta que el puerto se recolocaba por casualidad. Ahora el arranque del DSP la borra antes de configurar el puerto (2 palabras de código propio).
- **Probado en el aparato** con la build de desarrollo equivalente (RH36): Stock+ funciona en los primeros segundos tras encender en frío. **Haz una copia de la tarjeta SD.**

**English.** Two new builds (the earlier ones stay in the installer):
- **Alpha 0.03** (marker `A0.03`): Alpha 0.02 with the fix below; the same features as in the [manual](docs/MANUAL_EN.md).
- **Alpha 0.03S** (marker `A0.03S`): Alpha 0.03 without project copy, pack delete or sample copy; nothing of the mod creates, changes or deletes files on the card.

Fix:
- **The Stock+ page works from power-on.** In Alpha 0.01 / 0.02, right after switching the device on (not after installing), Stock+ could do nothing for a few minutes. The cause is in the original firmware: the voices' DSP does not initialise, at start-up, the configuration word of its link to the main processor, and with some power-on memory contents that link switches to 16-bit words while the processor sends 24; everything Stock+ wrote was lost until the link happened to fall back into step. Now the DSP's start-up clears that word before it sets up the link (2 words of our own code).
- **Tested on the device** with the equivalent development build (RH36): Stock+ works in the first seconds after a cold start. **Back up the SD card.**

## Alpha 0.02 (2026-10-25)

**Español.** Dos versiones nuevas (las anteriores siguen en el instalador):
- **Alpha 0.02** (marca `A0.02`): todas las funciones del [manual](docs/MANUAL.md).
- **Alpha 0.02S** (marca `A0.02S`): Alpha 0.02 sin la copia de proyectos, el borrado de packs ni la copia de samples; nada del mod crea, modifica ni borra ficheros en la tarjeta.

Novedades:
- **La página Stock+ completa** (el botón de la pista elegida otra vez):
  - K5 ring mod (Shift: su frecuencia);
  - K6 pitch follow (Shift: tipo de filtro stock / 24 dB / comb sobre los knobs de filtro del stock; el LED, del color del tipo);
  - K7 **stretch** 0,25×-4× sin cambiar el tono (Shift: bitcrush);
  - K8 scan del punto de inicio (Shift: su profundidad).

  Clear + K5-K8 devuelve las dos capas al valor por defecto. Se guarda con el proyecto; los proyectos de Alpha 0.01 cargan como estaban.
- **Fixed Recording al tempo del reloj MIDI externo** (el arreglo de mefisme, antes en A0.01F / A01FS).
- **Arreglo:** las palabras de la página Stock+ ya no comparten memoria del DSP con el sample de la pista 8 (en Alpha 0.01 podía notarse en la pista 8 con la envolvente o el LFO de tono).
- **Probado en el aparato** con builds de desarrollo: el DSP con todo encendido en las 8 pistas, más reverb y delay, 2 minutos sin cortes; la página, sus knobs y el guardado. **Haz una copia de la tarjeta SD.**

**English.** Two new builds (the earlier ones stay in the installer):
- **Alpha 0.02** (marker `A0.02`): every feature in the [manual](docs/MANUAL_EN.md).
- **Alpha 0.02S** (marker `A0.02S`): Alpha 0.02 without project copy, pack delete or sample copy; nothing of the mod creates, changes or deletes files on the card.

What's new:
- **The full Stock+ page** (press the selected track's button again):
  - K5 ring mod (Shift: its frequency);
  - K6 pitch follow (Shift: filter type stock / 24 dB / comb on the stock filter knobs; its LED in the type's colour);
  - K7 **stretch** 0.25×-4× without changing pitch (Shift: bitcrush);
  - K8 start-point scan (Shift: its depth).

  Clear + K5-K8 resets both layers. Saved with the project; Alpha 0.01 projects load as they were.
- **Fixed Recording at the external MIDI clock's tempo** (mefisme's fix, previously in A0.01F / A01FS).
- **Fix:** the Stock+ page's words no longer share DSP memory with track 8's sample (in Alpha 0.01 it could be heard on track 8 with the pitch envelope or LFO).
- **Tested on the device** with development builds: the DSP with everything on all 8 tracks plus reverb and delay, 2 minutes without dropouts; the page, its knobs and saving. **Back up the SD card.**

## Alpha 0.01F / A01FS (2026-10-24)

> ⚠️ **Fallo conocido de Alpha 0.01, 0.01S, A0.01F y A01FS: pista 8.** Los valores de la página Stock+ (envolvente y LFO de tono) estaban en la memoria del DSP donde la pista 8 lee su sample mientras suena, y se escriben siempre, aunque no uses la página. Con algo sonando en la pista 8 puede oírse chirridos, clics o siseo, y el tono puede irse. **Arreglado en Alpha 0.02: actualiza.** Alpha 0.0 / 0.0S no lo tienen.
>
> ⚠️ **Known bug in Alpha 0.01, 0.01S, A0.01F and A01FS: track 8.** The Stock+ page's values (pitch envelope and LFO) sat in the DSP memory where track 8 reads its sample while it plays, and they are written all the time, even if you never use the page. With something playing on track 8 you may hear chirps, clicks or hiss, and its pitch may drift. **Fixed in Alpha 0.02: please update.** Alpha 0.0 / 0.0S are not affected.

**Español.** Dos versiones con un arreglo de Fixed Recording ([detalles](docs/FIXEDREC.md)):
- **Alpha 0.01F** (marca `A0.01F`): Alpha 0.01 + el arreglo.
- **A01FS** (marca `A01FS`): Alpha 0.01S + el arreglo.

Con un reloj MIDI externo, Fixed Recording usa el tempo del reloj, no el del proyecto. Sin reloj externo, usa el tempo del proyecto, como el original. Instalador: `firmware/a0.01f/a001f_uploader.html`.

Comprobado en emulación (17 casos) y en el aparato con la build de prueba FRD1 (el arreglo + el diagnóstico remoto de solo lectura). **Haz una copia de la tarjeta SD.**

**English.** Two builds with a Fixed Recording fix ([details](docs/FIXEDREC_EN.md)):
- **Alpha 0.01F** (marker `A0.01F`): Alpha 0.01 + the fix.
- **A01FS** (marker `A01FS`): Alpha 0.01S + the fix.

With an external MIDI clock, Fixed Recording uses the clock's tempo, not the project tempo. Without an external clock, it uses the project tempo, as the original. Installer: `firmware/a0.01f/a001f_uploader.html`.

Checked in emulation (17 cases) and on the device with the FRD1 test build (the fix + read-only remote diagnostics). **Back up the SD card.**

## Alpha 0.01 (2026-10-21)

> ⚠️ **Fallo conocido de Alpha 0.01, 0.01S, A0.01F y A01FS: pista 8.** Los valores de la página Stock+ (envolvente y LFO de tono) estaban en la memoria del DSP donde la pista 8 lee su sample mientras suena, y se escriben siempre, aunque no uses la página. Con algo sonando en la pista 8 puede oírse chirridos, clics o siseo, y el tono puede irse. **Arreglado en Alpha 0.02: actualiza.** Alpha 0.0 / 0.0S no lo tienen.
>
> ⚠️ **Known bug in Alpha 0.01, 0.01S, A0.01F and A01FS: track 8.** The Stock+ page's values (pitch envelope and LFO) sat in the DSP memory where track 8 reads its sample while it plays, and they are written all the time, even if you never use the page. With something playing on track 8 you may hear chirps, clicks or hiss, and its pitch may drift. **Fixed in Alpha 0.02: please update.** Alpha 0.0 / 0.0S are not affected.

**Español.** Dos versiones nuevas (las anteriores siguen en el instalador):
- **Alpha 0.01** (marca `A0.01`): todas las funciones del [manual](docs/MANUAL.md).
- **Alpha 0.01S** (marca `A0.01S`): Alpha 0.01 sin la copia de proyectos, el borrado de packs ni la copia de samples; nada del mod crea, modifica ni borra ficheros en la tarjeta.

Novedades:
- **Página Stock+ de los knobs de pista:** pulsa otra vez el botón de la pista elegida. K1 / K2 = envolvente de tono (cantidad ±24 semitonos, caída de 5 ms a 4 s), K3 / K4 = LFO de tono (0,05-30 Hz, hasta 24 semitonos); Shift = ajuste fino, como en los knobs del original; se guarda con el proyecto. Es la primera función con código propio en el DSP de las voces (el DSP probado en el aparato con una build de diagnóstico; la página con sus knobs, de momento solo en emulación).
- **Borrar un pack** desde el aparato (Packs: Clear + pack, Clear + el mismo pack) y **copiar un sample** a otro hueco, también desde otro pack (Sample Rec: Duplicate + A, Duplicate + B).
- **Umbral del compresor master** en K5 de la vista Sidechain; Clear + knob de Sidechain, uno a uno.
- **Repetición de escena:** en el Mixer con Shift, la vuelta que suena en blanco.
- **Las dinámicas se graban** en el paso con Record (la velocity y el micropaso con que sonó).
- Arreglos: la cuenta atrás va al tempo del proyecto; los LEDs de los envíos tras Duplicate / Clear en la vista FX; la fila de dinámicas de la vista de probabilidad.

Comprobado en emulación (cada función con su prueba; 121 gestos y acciones de uso normal iguales al original salvo lo añadido). **Haz una copia de la tarjeta SD.**

**English.** Two new builds (the earlier ones stay in the installer):
- **Alpha 0.01** (marker `A0.01`): every feature of the [manual](docs/MANUAL_EN.md).
- **Alpha 0.01S** (marker `A0.01S`): Alpha 0.01 without the project copy, the pack delete and the sample copy; nothing of the mod creates, changes or deletes files on the card.

New:
- **The Stock+ track knob page:** press the selected track's button again. K1 / K2 = pitch envelope (amount ±24 semitones, decay 5 ms to 4 s), K3 / K4 = pitch LFO (0.05-30 Hz, up to 24 semitones); Shift = fine control, as on the original knobs; saved with the project. The first feature with its own code in the voices' DSP (the DSP tested on the device with a diagnostic build; the page and its knobs so far in emulation only).
- **Delete a pack** on the device (Packs: Clear + pack, Clear + the same pack) and **copy a sample** to another slot, also from another pack (Sample Rec: Duplicate + A, Duplicate + B).
- **Master compressor threshold** on K5 of the Sidechain view; Clear + a Sidechain knob, one at a time.
- **Scene repeat:** in the Mixer with Shift, the repeat that is playing shows white.
- **Dynamics are recorded** into the step with Record (the velocity and micro step it played with).
- Fixes: the count-in follows the project's tempo; the send LEDs after Duplicate / Clear in the FX view; the dynamics row of the probability view.

Checked in emulation (each feature with its test; 121 gestures and ordinary actions identical to the original except what is added). **Back up the SD card.**

## Alpha 0.0 (2026-10-19)

**Español.** Primera versión pública de Circuit Remix: un port de las funciones de CIRCUIT-HACKS (Circuit Tracks) al Circuit Rhythm 2.0.1 (build 5706), con características exclusivas. Dos versiones:
- **Alpha 0.0** (marca `A0.0`): todas las funciones del [manual](docs/MANUAL.md).
- **Alpha 0.0S** (marca `A0.0S`): Alpha 0.0 sin la copia de proyectos; nada del mod crea, modifica ni borra ficheros en la tarjeta.

Comprobado en emulación (el código del aparato sobre un volcado de su memoria): cada función con su prueba, y que no se pierde nada del firmware original (115 gestos y acciones de uso normal iguales al original salvo lo añadido). Sin el diagnóstico remoto por SysEx de las versiones de desarrollo. En el aparato se han probado las primeras funciones y que los datos propios se guardan y se cargan con el proyecto; el resto está pendiente: **haz una copia de la tarjeta SD**.

**English.** First public release of Circuit Remix: a port of the CIRCUIT-HACKS (Circuit Tracks) features to the Circuit Rhythm 2.0.1 (build 5706), with exclusive features. Two builds:
- **Alpha 0.0** (marker `A0.0`): every feature of the [manual](docs/MANUAL_EN.md).
- **Alpha 0.0S** (marker `A0.0S`): Alpha 0.0 without the project copy; nothing of the mod creates, changes or deletes files on the card.

Checked in emulation (the device's code run on a dump of its memory): each feature with its test, and that nothing of the original firmware is lost (115 gestures and ordinary actions identical to the original except what is added). Without the remote SysEx diagnostics of the development builds. On the device, the first features and the saving / loading of the mod's own data with the project have been tested; the rest is pending: **back up the SD card**.
