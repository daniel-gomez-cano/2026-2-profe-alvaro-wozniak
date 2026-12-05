# Construccion en dos etapas.
#
# Antes habia una sola etapa que copiaba target/*.jar: si el JAR no se habia
# compilado a mano antes, "docker compose up --build" fallaba con
# "target/receiver-iot-0.0.1-SNAPSHOT.jar: not found". Ahora el JAR se compila
# dentro de la imagen, de modo que el arranque es un solo comando.
#
# Etapa 1: compilar el JAR con Maven y Java 17.
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /build
# Se copia todo el proyecto (el .dockerignore deja fuera target, .git, etc.).
COPY . .
RUN mvn -B -q clean package -DskipTests

# Etapa 2: imagen de ejecucion. Basta el entorno de ejecucion, no el JDK.
FROM eclipse-temurin:17-jre-noble
LABEL authors="alvaro-salazar"
WORKDIR /app

COPY --from=build /build/target/receiver-iot-*.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]
