// Places the slide furniture built by talk.lua: the footer bar (logo | author | event | date |
// slide number) and, in a format that has one, the logo in the top right corner.
//
// On screen there is one of each, attached to the scaled slide area, that follows the
// current slide. In the print view (?print-pdf) every page gets its own copy.
(function () {
    function setup(deck) {
        const template = document.getElementById('talk-furniture');
        if (!template) return;
        const slides = deck.getSlides();

        function configure(furniture, slide) {
            // a slide with a background colour of its own passes it on to the bar
            const colour = slide.getAttribute('data-background-color');
            const background = deck.getSlideBackground(slide);
            const light = [slide, background].some((element) => element && element.classList.contains('has-light-background'));
            const { footer, logo } = furniture;
            footer.style.background = colour || '';
            footer.classList.toggle('on-light', Boolean(colour) && light);
            footer.hidden = slide.getAttribute('data-footer') === 'false';
            footer.querySelector('.talk-footer-number').textContent = slides.indexOf(slide) + 1;
            if (logo) logo.hidden = slide.getAttribute('data-logo') === 'false';
        }

        // a copy of the furniture, appended to the element that is as large as the page
        function create(parent) {
            const copy = template.content.cloneNode(true);
            const furniture = { footer: copy.querySelector('.talk-footer'), logo: copy.querySelector('.talk-slide-logo') };
            parent.appendChild(copy);
            return furniture;
        }

        if (deck.isPrintView()) {
            const paginate = () => {
                slides.forEach((slide) => {
                    const page = slide.closest('.pdf-page');
                    if (!page || page.querySelector(':scope > .talk-footer')) return;
                    configure(create(page), slide);
                });
            };
            if (document.querySelector('.reveal .slides .pdf-page')) paginate();
            else deck.on('pdf-ready', paginate);
            return;
        }

        const furniture = create(deck.getSlidesElement());
        const update = () => {
            const slide = deck.getCurrentSlide();
            if (slide) configure(furniture, slide);
        };
        deck.on('slidechanged', update);
        update();

        // reveal sizes stretched images when it lays out the slides, but loads images only near
        // the current slide: one that arrives after a jump would keep the height 0 of that layout
        deck.getSlidesElement().addEventListener('load', (event) => {
            if (event.target.matches('img.r-stretch, img.stretch')) deck.layout();
        }, true);
    }

    function start() {
        const deck = window.Reveal;
        if (!deck) return;
        if (deck.isReady()) setup(deck);
        else deck.on('ready', () => setup(deck));
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
})();
