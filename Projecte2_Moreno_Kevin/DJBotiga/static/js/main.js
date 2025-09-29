

            function setupImageChange(container) {
                let images = container.querySelectorAll(".imagen-variant");
                let index = 0;
        
                if (images.length > 1) {
                    container.addEventListener("mouseenter", function () {
                        container.dataset.interval = setInterval(() => {
                            images.forEach(img => img.style.opacity = 0);
                            images[index].style.opacity = 1;
                            index = (index + 1) % images.length;
                        }, 1000);
                    });
        
                    container.addEventListener("mouseleave", function () {
                        clearInterval(container.dataset.interval);
                        images.forEach(img => img.style.opacity = 1);
                    });
                }
            }
            
            function cambiarImagen(productoId, nuevaImagen, color, preu, descompte, variantId, imagenes) {
                let productoContainer = document.querySelector(`#producto-${productoId}`);
                if (!productoContainer) return;
            
                let imagenContainer = productoContainer.querySelector(".imagenes-variant");
                let stockElement = productoContainer.querySelector(".stock");
                let precioElement = productoContainer.querySelector(".precio p");
            
           
                let enlaceProducto = document.querySelector(`#producto-link-${productoId}`);
                if (enlaceProducto) {
                    enlaceProducto.href = `/variants/${variantId}/`;
                }
  
                let nuevasImagenes = imagenes.map((img, index) =>
                    `<img class="imagen-variant" src="${img}" style="opacity: ${index === 0 ? 1 : 0};">`
                ).join("");
            
  
                let iconoFavorito = imagenContainer.querySelector("#fav");
                let descuentoEtiquetaHTML = '';
                if (descompte && Number(descompte) > 0) {
                    descuentoEtiquetaHTML = `<div class="descuento-etiqueta">${descompte}%</div>`;
                }

                imagenContainer.innerHTML = `
                    ${descuentoEtiquetaHTML}
                    ${iconoFavorito ? iconoFavorito.outerHTML : ''}
                    ${nuevasImagenes}
                `;

                setupImageChange(imagenContainer);
            
                if (precioElement) {
                    precioElement.innerText = `${preu} €`;
                }

                let nuevaEtiqueta = productoContainer.querySelector(".descuento-etiqueta");
                if (nuevaEtiqueta) {
                    nuevaEtiqueta.style.display = "block";
                }

                fetch(`/obtener_stock/${variantId}/`)
                    .then(response => response.json())
                    .then(data => {
                        if (data.stock > 0) {
                            stockElement.innerHTML = "<span>En stock</span>";
                            stockElement.classList.remove("sin-stock");
                        } else {
                            stockElement.innerHTML = "<span class='sin-stock'>Sense stock</span>";
                            stockElement.classList.add("sin-stock");
                        }
                    })
                    .catch(error => console.error("Error obteniendo stock:", error));
            }
            
            
            
            document.addEventListener("DOMContentLoaded", function () {
                document.querySelectorAll(".producto").forEach(producto => {
                    let imagenContainer = producto.querySelector(".imagenes-variant");
                    if (imagenContainer) {
                        setupImageChange(imagenContainer);
                    }
                });
            });
